from fastapi import APIRouter
from app.api.admin import router as admin_router
from app.api.auth import router as auth_router
from app.api.patient import router as patient_router
from app.api.caregiver import router as caregiver_router
from app.api.medication import router as medication_router
from app.api.users import router as users_router
from app.api.webhooks import router as webhooks_router
from app.api.api_keys import router as api_keys_router

router = APIRouter()
router.include_router(admin_router, prefix="/admin", tags=["admin"])
router.include_router(auth_router, prefix="/auth", tags=["auth"])
router.include_router(users_router, prefix="/users", tags=["users"])
router.include_router(patient_router, prefix="/patient", tags=["patients"])
router.include_router(caregiver_router, prefix="/caregiver", tags=["caregiver"])
router.include_router(medication_router, prefix="/medications", tags=["medications"])
router.include_router(webhooks_router, prefix="/webhooks", tags=["webhooks"])
router.include_router(api_keys_router, prefix="/api-keys", tags=["api-keys"])
