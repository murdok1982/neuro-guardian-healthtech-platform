from fastapi import APIRouter
from app.api.v2 import auth_v2, patient_v2, caregiver_v2

router = APIRouter()
router.include_router(auth_v2.router, prefix="/auth", tags=["auth-v2"])
router.include_router(patient_v2.router, prefix="/patient", tags=["patients-v2"])
router.include_router(caregiver_v2.router, prefix="/caregiver", tags=["caregiver-v2"])
