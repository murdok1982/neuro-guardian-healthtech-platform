def test_pending_medications_caregiver_forbidden(client, caregiver_headers):
    resp = client.get("/api/v1/medications/pending", headers=caregiver_headers)
    assert resp.status_code == 403


def test_pending_medications_patient_no_profile(client, patient_headers):
    # Paciente sin perfil Patient en la tabla → 404
    resp = client.get("/api/v1/medications/pending", headers=patient_headers)
    assert resp.status_code == 404


def test_pending_medications_unauthenticated(client):
    resp = client.get("/api/v1/medications/pending")
    assert resp.status_code == 401
