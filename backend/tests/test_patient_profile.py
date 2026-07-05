from app.core.database import SessionLocal
from app.models import Patient


def test_patient_can_fetch_own_profile(client, registered_patient, registered_caregiver):
    patient_user_id = registered_patient["user"]["id"]
    caregiver_user_id = registered_caregiver["user"]["id"]

    db = SessionLocal()
    try:
        patient = Patient(user_id=patient_user_id, caregiver_id=caregiver_user_id)
        db.add(patient)
        db.commit()
        db.refresh(patient)
    finally:
        db.close()

    response = client.get(
        "/api/v1/patient/me/profile",
        headers={"Authorization": f"Bearer {registered_patient['access_token']}"},
    )

    assert response.status_code == 200
    assert response.json()["user_id"] == patient_user_id
