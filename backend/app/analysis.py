import os
from dataclasses import dataclass
from typing import Literal

import httpx
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from .models import Ticket, TicketCategory, TicketPriority


class AnalysisCandidate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    summary: str = Field(min_length=1, max_length=500)
    category: TicketCategory
    priority: TicketPriority


class AnalysisResponse(AnalysisCandidate):
    source: Literal["llm", "fallback"]
    provider_error: str | None = None


ANALYSIS_JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string", "minLength": 1, "maxLength": 500},
        "category": {
            "type": "string",
            "enum": ["Technical", "Billing", "Account", "Other"],
        },
        "priority": {
            "type": "string",
            "enum": ["Low", "Medium", "High", "Critical"],
        },
    },
    "required": ["summary", "category", "priority"],
    "additionalProperties": False,
}


@dataclass(frozen=True)
class ProviderConfig:
    api_key: str
    base_url: str
    model: str
    timeout_seconds: float


def provider_config() -> ProviderConfig:
    try:
        timeout = float(os.getenv("LLM_TIMEOUT_SECONDS", "15"))
    except ValueError:
        timeout = 15.0
    timeout = min(max(timeout, 1.0), 30.0)
    return ProviderConfig(
        api_key=os.getenv("LLM_API_KEY", "").strip(),
        base_url=os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/"),
        model=os.getenv("LLM_MODEL", "openai/gpt-oss-20b").strip(),
        timeout_seconds=timeout,
)


def deterministic_fallback(ticket: Ticket) -> AnalysisCandidate:
    text = " ".join(ticket.description.split())
    summary = text[:497].rstrip()
    if len(text) > 497:
        summary = f"{summary}..."
    summary = summary[:500].strip() or ticket.title[:500].strip()

    searchable = f"{ticket.title} {ticket.description}".lower()
    if any(word in searchable for word in ("invoice", "payment", "refund", "charge", "billing")):
        category = TicketCategory.BILLING
    elif any(word in searchable for word in ("login", "password", "email", "account", "sign in")):
        category = TicketCategory.ACCOUNT
    elif any(word in searchable for word in ("error", "bug", "crash", "server", "api", "technical")):
        category = TicketCategory.TECHNICAL
    else:
        category = TicketCategory.OTHER

    if any(word in searchable for word in ("outage", "critical", "data loss", "security", "breach")):
        priority = TicketPriority.CRITICAL
    elif any(word in searchable for word in ("urgent", "cannot", "failed", "broken", "blocked")):
        priority = TicketPriority.HIGH
    elif any(word in searchable for word in ("request", "question", "how", "help")):
        priority = TicketPriority.LOW
    else:
        priority = TicketPriority.MEDIUM

    return AnalysisCandidate(summary=summary, category=category, priority=priority)


class GroqAnalysisProvider:
    def __init__(
        self,
        config: ProviderConfig,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.config = config
        self.transport = transport

    async def analyze(self, title: str, description: str) -> AnalysisCandidate:
        payload = {
            "model": self.config.model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "Analyze a customer support complaint and return only the structured JSON "
                        "requested by the schema. Use no customer identity fields. "
                        "Produce a concise, factual summary."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Ticket title:\n{title[:160]}\n\n"
                        f"Complaint description:\n{description[:4000]}"
                    ),
                },
            ],
            "temperature": 0,
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": "ticket_analysis",
                    "strict": True,
                    "schema": ANALYSIS_JSON_SCHEMA,
                },
            },
        }
        timeout = httpx.Timeout(self.config.timeout_seconds)
        async with httpx.AsyncClient(
            transport=self.transport,
            timeout=timeout,
            headers={
                "Authorization": f"Bearer {self.config.api_key}",
                "Content-Type": "application/json",
            },
        ) as client:
            response = await client.post(
                f"{self.config.base_url}/chat/completions",
                json=payload,
            )

        if response.status_code == 429:
            raise RateLimitError
        if response.status_code >= 400:
            raise ProviderResponseError

        try:
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            if isinstance(content, list):
                content = "".join(
                    item.get("text", "") for item in content if isinstance(item, dict)
                )
            if not isinstance(content, str):
                raise InvalidProviderResponse
            return AnalysisCandidate.model_validate_json(content)
        except (KeyError, IndexError, TypeError, ValidationError, ValueError) as exc:
            raise InvalidProviderResponse from exc


class ProviderFailure(Exception):
    pass


class RateLimitError(ProviderFailure):
    pass


class ProviderResponseError(ProviderFailure):
    pass


class InvalidProviderResponse(ProviderFailure):
    pass


async def analyze_ticket(ticket: Ticket) -> AnalysisResponse:
    config = provider_config()
    fallback = deterministic_fallback(ticket)

    if not config.api_key:
        return AnalysisResponse(
            **fallback.model_dump(),
            source="fallback",
            provider_error="LLM credentials not configured",
        )

    try:
        candidate = await GroqAnalysisProvider(config).analyze(ticket.title, ticket.description)
        return AnalysisResponse(**candidate.model_dump(), source="llm", provider_error=None)
    except RateLimitError:
        return AnalysisResponse(
            **fallback.model_dump(),
            source="fallback",
            provider_error="Provider rate limit reached",
        )
    except httpx.TimeoutException:
        return AnalysisResponse(
            **fallback.model_dump(),
            source="fallback",
            provider_error="Provider request timed out",
        )
    except httpx.NetworkError:
        return AnalysisResponse(
            **fallback.model_dump(),
            source="fallback",
            provider_error="Provider network unavailable",
        )
    except (ProviderFailure, httpx.HTTPError):
        return AnalysisResponse(
            **fallback.model_dump(),
            source="fallback",
            provider_error="Provider returned an invalid or failed response",
        )
