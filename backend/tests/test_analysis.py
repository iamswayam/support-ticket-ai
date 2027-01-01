import asyncio

import httpx
from app.analysis import (
    GroqAnalysisProvider,
    InvalidProviderResponse,
    ProviderConfig,
    RateLimitError,
)


def run(coro):
    return asyncio.run(coro)


def test_groq_structured_response_and_privacy() -> None:
    seen_payload = None

    async def handler(request: httpx.Request) -> httpx.Response:
        nonlocal seen_payload
        seen_payload = request.read().decode("utf-8")
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": (
                                '{"summary":"Password reset failed","category":"Account",'
                                '"priority":"High"}'
                            )
                        }
                    }
                ]
            },
        )

    provider = GroqAnalysisProvider(
        ProviderConfig(
            api_key="test-key",
            base_url="https://example.test/v1",
            model="openai/gpt-oss-20b",
            timeout_seconds=5,
        ),
        transport=httpx.MockTransport(handler),
    )

    candidate = run(provider.analyze("Synthetic login issue", "Customer cannot reset a password"))

    assert candidate.summary == "Password reset failed"
    assert candidate.category.value == "Account"
    assert candidate.priority.value == "High"
    assert "Asha Rao" not in seen_payload
    assert "asha@example.com" not in seen_payload


def test_groq_rate_limit() -> None:
    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, json={"error": {"message": "limited"}})

    provider = GroqAnalysisProvider(
        ProviderConfig("test-key", "https://example.test/v1", "openai/gpt-oss-20b", 5),
        transport=httpx.MockTransport(handler),
    )

    try:
        run(provider.analyze("Synthetic billing issue", "Charge needs review"))
        raise AssertionError("Expected rate limit")
    except RateLimitError:
        pass


def test_groq_network_failure() -> None:
    async def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("network unavailable", request=request)

    provider = GroqAnalysisProvider(
        ProviderConfig("test-key", "https://example.test/v1", "openai/gpt-oss-20b", 5),
        transport=httpx.MockTransport(handler),
    )

    try:
        run(provider.analyze("Synthetic outage", "Service is unavailable"))
        raise AssertionError("Expected network failure")
    except httpx.ConnectError:
        pass


def test_groq_timeout_failure() -> None:
    async def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timed out", request=request)

    provider = GroqAnalysisProvider(
        ProviderConfig("test-key", "https://example.test/v1", "openai/gpt-oss-20b", 5),
        transport=httpx.MockTransport(handler),
    )

    try:
        run(provider.analyze("Synthetic timeout", "The request is slow"))
        raise AssertionError("Expected timeout")
    except httpx.ReadTimeout:
        pass


def test_groq_invalid_structured_response() -> None:
    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": '{"summary":"No category","category":"Security","priority":"Urgent"}'
                        }
                    }
                ]
            },
        )

    provider = GroqAnalysisProvider(
        ProviderConfig("test-key", "https://example.test/v1", "openai/gpt-oss-20b", 5),
        transport=httpx.MockTransport(handler),
    )

    try:
        run(provider.analyze("Synthetic invalid", "Invalid provider output"))
        raise AssertionError("Expected invalid response")
    except InvalidProviderResponse:
        pass


def test_missing_credentials_return_labeled_fallback(monkeypatch) -> None:
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    from app.analysis import analyze_ticket
    from app.models import Ticket

    ticket = Ticket(
        title="Synthetic payment issue",
        description="A duplicate invoice charge needs review.",
        customer_name="Synthetic",
        email="synthetic@example.com",
    )

    result = run(analyze_ticket(ticket))

    assert result.source == "fallback"
    assert result.provider_error == "LLM credentials not configured"


def test_service_maps_provider_failures_to_labeled_fallback(monkeypatch) -> None:
    import app.analysis as analysis_module
    from app.models import Ticket

    ticket = Ticket(
        title="Synthetic technical issue",
        description="The synthetic API is broken and cannot complete requests.",
        customer_name="Synthetic",
        email="synthetic@example.com",
    )
    monkeypatch.setenv("LLM_API_KEY", "mock-key")
    monkeypatch.setenv("LLM_BASE_URL", "https://example.test/v1")
    monkeypatch.setenv("LLM_MODEL", "openai/gpt-oss-20b")

    cases = [
        (RateLimitError(), "Provider rate limit reached"),
        (httpx.ReadTimeout("timeout"), "Provider request timed out"),
        (httpx.ConnectError("network"), "Provider network unavailable"),
        (InvalidProviderResponse(), "Provider returned an invalid or failed response"),
    ]

    for failure, provider_error in cases:
        async def fail(*args, failure=failure, **kwargs):
            raise failure

        monkeypatch.setattr(analysis_module.GroqAnalysisProvider, "analyze", fail)
        result = run(analysis_module.analyze_ticket(ticket))

        assert result.source == "fallback"
        assert result.provider_error == provider_error
