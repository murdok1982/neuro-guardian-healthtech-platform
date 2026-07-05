from dataclasses import dataclass


@dataclass(frozen=True)
class Coordinates:
    lat: float
    lng: float

    def __post_init__(self) -> None:
        if not (-90 <= self.lat <= 90):
            raise ValueError(f"lat debe estar entre -90 y 90, recibido: {self.lat}")
        if not (-180 <= self.lng <= 180):
            raise ValueError(f"lng debe estar entre -180 y 180, recibido: {self.lng}")
