from fastapi import APIRouter, Response

from services.api.app.modules.config.schemas import ConfigPublishRequest, ConfigRollbackRequest
from services.api.app.modules.config.service import ConfigService
from services.api.app.seeds.default_config import seed_all_config

router = APIRouter(tags=["config"])


@router.get("/api/v1/config/defaults")
def read_default_config() -> dict[str, object]:
    return seed_all_config()


@router.get("/api/v1/config/bundle")
def read_config_bundle(namespace: str, response: Response) -> dict[str, object]:
    bundle, cache_status = ConfigService().get_bundle(namespace)
    response.headers["x-config-cache"] = cache_status
    return {"data": bundle}


@router.post("/api/v1/admin/config/{namespace}/publish")
def publish_config(namespace: str, payload: ConfigPublishRequest) -> dict[str, object]:
    return {"data": ConfigService().publish(namespace, payload)}


@router.post("/api/v1/admin/config/{namespace}/rollback")
def rollback_config(namespace: str, payload: ConfigRollbackRequest) -> dict[str, object]:
    return {
        "data": ConfigService().rollback(
            namespace,
            payload.target_version,
            payload.operator_id,
        )
    }
