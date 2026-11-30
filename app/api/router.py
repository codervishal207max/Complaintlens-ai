from fastapi import APIRouter

from app.api.v1 import clusters, complaints, dashboard, geo, interventions, recommendations, root_cause, uploads

api_router = APIRouter()
for m in (dashboard, geo, complaints, clusters, root_cause, recommendations, interventions, uploads):
    api_router.include_router(m.router)
