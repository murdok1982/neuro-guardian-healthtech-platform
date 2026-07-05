from abc import ABC, abstractmethod
from typing import List, Optional

from app.domain.entities.patient import Patient


class PatientRepository(ABC):

    @abstractmethod
    def get_by_id(self, patient_id: str) -> Optional[Patient]: ...

    @abstractmethod
    def get_by_user_id(self, user_id: str) -> Optional[Patient]: ...

    @abstractmethod
    def get_by_caregiver_id(self, caregiver_id: str) -> List[Patient]: ...

    @abstractmethod
    def save(self, patient: Patient) -> Patient: ...

    @abstractmethod
    def update(self, patient: Patient) -> Patient: ...

    @abstractmethod
    def exists_by_user_id(self, user_id: str) -> bool: ...
