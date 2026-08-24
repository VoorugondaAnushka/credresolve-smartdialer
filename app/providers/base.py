from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class ProviderCallResult:
    provider_call_id: str


class TelecomProvider(ABC):

    @abstractmethod
    def initiate_call(
        self,
        phone_number: str,
    ) -> ProviderCallResult:
        """Initiate an outbound call."""
        raise NotImplementedError