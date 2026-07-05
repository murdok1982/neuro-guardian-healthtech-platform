import enum
from sqlalchemy import Boolean, Column, Enum, ForeignKey, Integer, String, DateTime, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSONB
import uuid

from app.core.database import Base


def generate_uuid():
    return str(uuid.uuid4())


__all__ = [
    "User",
    "Patient",
    "Medication",
    "MedicationLog",
    "MedicationLogStatus",
    "CaregiverInvitation",
    "InvitationStatus",
    "DomainEventModel",
    "WebhookModel",
    "ApiKeyModel",
    "RevokedRefreshToken",
]


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=generate_uuid)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)
    is_active = Column(Boolean, default=True)
    is_caregiver = Column(Boolean, default=False)
    device_token = Column(String, nullable=True, index=False)
    phone_number = Column(String(30), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    patients = relationship("Patient", back_populates="caregiver", foreign_keys="Patient.caregiver_id")
    invitations = relationship("CaregiverInvitation", back_populates="caregiver")


class Patient(Base):
    __tablename__ = "patients"

    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, unique=True)
    caregiver_id = Column(String, ForeignKey("users.id"), nullable=False)

    address = Column(String, nullable=True)
    home_lat = Column(Float, nullable=True)
    home_lng = Column(Float, nullable=True)
    safe_radius_meters = Column(Integer, default=500)

    last_known_lat = Column(Float, nullable=True)
    last_known_lng = Column(Float, nullable=True)
    last_known_status = Column(String, default="OK", server_default="OK")

    user = relationship("User", foreign_keys=[user_id])
    caregiver = relationship("User", back_populates="patients", foreign_keys=[caregiver_id])
    medications = relationship("Medication", back_populates="patient")


class Medication(Base):
    __tablename__ = "medications"

    id = Column(String, primary_key=True, default=generate_uuid)
    patient_id = Column(String, ForeignKey("patients.id"))
    name = Column(String)
    dosage = Column(String)
    schedule_time = Column(String)
    medication_appearance = Column("visual_description", String)
    is_active = Column(Boolean, default=True)

    patient = relationship("Patient", back_populates="medications")
    logs = relationship("MedicationLog", back_populates="medication")


class MedicationLogStatus(str, enum.Enum):
    confirmed = "confirmed"
    skipped = "skipped"
    late = "late"


class MedicationLog(Base):
    __tablename__ = "medication_logs"

    id = Column(String, primary_key=True, default=generate_uuid)
    medication_id = Column(String, ForeignKey("medications.id"), nullable=False, index=True)
    confirmed_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(Enum(MedicationLogStatus), nullable=False, default=MedicationLogStatus.confirmed)

    medication = relationship("Medication", back_populates="logs")


class InvitationStatus(str, enum.Enum):
    pending = "pending"
    accepted = "accepted"
    rejected = "rejected"


class CaregiverInvitation(Base):
    __tablename__ = "caregiver_invitations"

    id = Column(String, primary_key=True, default=generate_uuid)
    caregiver_id = Column(String, ForeignKey("users.id"), nullable=False)
    patient_email = Column(String, nullable=False)
    status = Column(Enum(InvitationStatus), nullable=False, default=InvitationStatus.pending)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)

    caregiver = relationship("User", back_populates="invitations", foreign_keys=[caregiver_id])


class DomainEventModel(Base):
    __tablename__ = "domain_events"

    id = Column(String, primary_key=True)
    aggregate_type = Column(String, nullable=False, index=True)
    aggregate_id = Column(String, nullable=False, index=True)
    event_type = Column(String, nullable=False, index=True)
    data = Column(JSONB, nullable=False, default=dict)
    version = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime(timezone=True), nullable=False)


class WebhookModel(Base):
    __tablename__ = "webhooks"

    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False, index=True)
    url = Column(String, nullable=False)
    secret = Column(String, nullable=False)
    events = Column(JSONB, nullable=False, default=list)
    is_active = Column(Boolean, default=True)
    retry_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), nullable=False)


class ApiKeyModel(Base):
    __tablename__ = "api_keys"

    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False, index=True)
    key_hash = Column(String, nullable=False)
    name = Column(String, nullable=False)
    scopes = Column(JSONB, nullable=False, default=list)
    is_active = Column(Boolean, default=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False)


class RevokedRefreshToken(Base):
    __tablename__ = "revoked_refresh_tokens"

    id = Column(String, primary_key=True)
    jti = Column(String, unique=True, nullable=False, index=True)
    user_id = Column(String, nullable=False, index=True)
    revoked_at = Column(DateTime(timezone=True), nullable=False)
