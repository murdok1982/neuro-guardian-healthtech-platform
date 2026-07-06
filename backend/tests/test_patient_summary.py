from app.core.database import SessionLocal
from app.models import Medication, Patient, User


def test_patient_summary_includes_medication_context(client, disable_rate_limit):
    patient_resp = client.post(
        "/api/v1/auth/register",
        json={
            "email": "patient-summary@test.com",
            "full_name": "Paciente Summary",
            "password": "Test1234!",
            "is_caregiver": False,
        },
    )
    caregiver_resp = client.post(
        "/api/v1/auth/register",
        json={
            "email": "caregiver-summary@test.com",
            "full_name": "Cuidador Summary",
            "password": "Care1234!",
            "is_caregiver": True,
        },
    )

    assert patient_resp.status_code == 201
    assert caregiver_resp.status_code == 201

    db = SessionLocal()
    try:
        caregiver = db.query(User).filter(User.email == "caregiver-summary@test.com").one()
        patient_user = db.query(User).filter(User.email == "patient-summary@test.com").one()

        patient = Patient(
            user_id=patient_user.id,
            caregiver_id=caregiver.id,
            last_known_status="OK",
        )
        db.add(patient)
        db.commit()
        db.refresh(patient)

        db.add(
            Medication(
                patient_id=patient.id,
                name="Donepezilo",
                dosage="10 mg",
                schedule_time="08:00",
                is_active=True,
            )
        )
        db.commit()
    finally:
        db.close()

    headers = {"Authorization": f"Bearer {patient_resp.json()['access_token']}"}
    response = client.get("/api/v1/patient/me/summary", headers=headers)

    assert response.status_code == 200
    data = response.json()
    assert data["last_known_status"] == "OK"
    assert data["active_medications_count"] == 1
    assert data["next_medication_name"] == "Donepezilo"
    assert data["next_medication_time"] == "08:00"
