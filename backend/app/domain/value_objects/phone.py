import re
from dataclasses import dataclass


_PHONE_PATTERN = re.compile(r"^\+?[1-9]\d{6,14}$")


@dataclass(frozen=True)
class Phone:
    value: str

    def __post_init__(self) -> None:
        if not _PHONE_PATTERN.match(self.value):
            raise ValueError(f"Teléfono inválido: {self.value}")
