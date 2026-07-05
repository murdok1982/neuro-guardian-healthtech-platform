from dataclasses import dataclass


_VALID_STATUSES = {"OK", "CONFUSED", "SOS", "WANDERING"}


@dataclass(frozen=True)
class HealthStatus:
    value: str

    def __post_init__(self) -> None:
        if self.value not in _VALID_STATUSES:
            raise ValueError(f"Status inválido: {self.value}. Válidos: {_VALID_STATUSES}")

    @property
    def is_alert(self) -> bool:
        return self.value != "OK"

    @property
    def is_sos(self) -> bool:
        return self.value == "SOS"
