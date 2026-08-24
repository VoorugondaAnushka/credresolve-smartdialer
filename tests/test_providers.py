from app.providers.mock import (
    FastMockProvider,
    UnreliableMockProvider,
)


def test_fast_provider_returns_provider_call_id():
    provider = FastMockProvider()

    result = provider.initiate_call("5550001234")

    assert result.provider_call_id == "fast-5550001234"


def test_unreliable_provider_returns_provider_call_id():
    provider = UnreliableMockProvider()

    result = provider.initiate_call("5550001234")

    assert result.provider_call_id == "unreliable-5550001234"