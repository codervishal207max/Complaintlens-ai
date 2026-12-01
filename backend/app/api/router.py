from fastapi import APIRouter, Depends

from app.api.v1 import clusters, complaints, dashboard, geo, interventions, recommendations, root_cause, uploads
from app.core.firebase_auth import require_current_user

api_router = APIRouter()
for m in (dashboard, geo, complaints, clusters, root_cause, recommendations, interventions, uploads):
    api_router.include_router(m.router, dependencies=[Depends(require_current_user)])
