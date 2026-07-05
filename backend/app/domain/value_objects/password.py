import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Password:
    value: str

    def __post_init__(self) -> None:
        if len(self.value) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres")
        if not re.search(r"[A-Z]", self.value):
            raise ValueError("La contraseña debe contener al menos una letra mayúscula")
        if not re.search(r"[0-9]", self.value):
            raise ValueError("La contraseña debe contener al menos un número")
        if not re.search(r"[^A-Za-z0-9]", self.value):
            raise ValueError("La contraseña debe contener al menos un carácter especial")
