from dataclasses import dataclass

from app.providers.base import (
    ProviderCallResult,
    TelecomProvider,
)


class FastMockProvider(TelecomProvider):
    """Fast and reliable mock provider."""

    def initiate_call(
        self,
        phone_number: str,
    ) -> ProviderCallResult:
        return ProviderCallResult(
            provider_call_id=f"fast-{phone_number}"
        )


class UnreliableMockProvider(TelecomProvider):
    """Mock provider used to simulate provider problems."""

    def initiate_call(
        self,
        phone_number: str,
    ) -> ProviderCallResult:
        return ProviderCallResult(
            provider_call_id=f"unreliable-{phone_number}"
        )