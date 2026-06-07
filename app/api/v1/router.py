from fastapi import APIRouter

from app.api.v1 import auth, connections, gateway, keys, playground, usage

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(connections.router)
api_router.include_router(usage.router)
api_router.include_router(keys.router)
api_router.include_router(playground.router)

gateway_router = APIRouter()
gateway_router.include_router(gateway.router)
