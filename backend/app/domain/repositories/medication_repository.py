from abc import ABC, abstractmethod
from typing import List, Optional

from app.domain.entities.medication import Medication


class MedicationRepository(ABC):

    @abstractmethod
    def get_by_id(self, medication_id: str) -> Optional[Medication]: ...

    @abstractmethod
    def get_by_patient_id(self, patient_id: str) -> List[Medication]: ...

    @abstractmethod
    def save(self, medication: Medication) -> Medication: ...

    @abstractmethod
    def update(self, medication: Medication) -> Medication: ...

    @abstractmethod
    def deactivate(self, medication_id: str) -> None: ...
