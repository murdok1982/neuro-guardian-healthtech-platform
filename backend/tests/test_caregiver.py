def test_activity_feed_requires_caregiver(client, patient_headers):
    resp = client.get("/api/v1/caregiver/activity", headers=patient_headers)
    assert resp.status_code == 403


def test_activity_feed_empty_for_new_caregiver(client, caregiver_headers):
    resp = client.get("/api/v1/caregiver/activity", headers=caregiver_headers)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_today_schedule_forbidden_for_caregiver(client, caregiver_headers):
    resp = client.get("/api/v1/medications/schedule/today", headers=caregiver_headers)
    assert resp.status_code == 403


def test_today_schedule_no_patient_profile(client, patient_headers):
    resp = client.get("/api/v1/medications/schedule/today", headers=patient_headers)
    assert resp.status_code == 404
