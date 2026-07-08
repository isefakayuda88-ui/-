from copy import deepcopy

from jsonschema import ValidationError, validate

from services.api.app.core.errors import BusinessError
from services.api.app.db.types import JsonDict, utc_now
from services.api.app.modules.admin.repository import AdminRepository
from services.api.app.modules.config.repository import ConfigRepository, checksum_payload
from services.api.app.modules.config.schemas import ConfigPublishRequest

CONFIG_CACHE: dict[str, JsonDict] = {}


class ConfigService:
    def __init__(self) -> None:
        self._repository = ConfigRepository()
        self._audit = AdminRepository()

    def get_bundle(self, namespace: str) -> tuple[JsonDict, str]:
        cache_key = f"active:{namespace}"
        if cache_key in CONFIG_CACHE:
            return deepcopy(CONFIG_CACHE[cache_key]), "hit"

        bundle = self._repository.get_active_bundle(namespace)
        if bundle is None:
            raise BusinessError(
                code="CONFIG_NOT_FOUND",
                message=f"Config namespace not found: {namespace}",
                status_code=404,
            )

        CONFIG_CACHE[cache_key] = deepcopy(bundle)
        return bundle, "miss"

    def publish(self, namespace: str, payload: ConfigPublishRequest) -> JsonDict:
        try:
            validate(instance=payload.value_json, schema=payload.schema_json)
        except ValidationError as exc:
            raise BusinessError(
                code="CONFIG_SCHEMA_INVALID",
                message="Config value_json does not match schema_json.",
                status_code=422,
                details={"path": list(exc.path), "reason": exc.message},
            ) from exc

        before = self._repository.get_active_bundle(namespace) or {}
        bundle = {
            "namespace": namespace,
            "schema_json": payload.schema_json,
            "value_json": payload.value_json,
            "version": payload.version,
            "status": "active",
            "gray_rule": payload.gray_rule,
            "effective_at": payload.effective_at or utc_now().isoformat(),
            "rollback_from": None,
            "checksum": checksum_payload(payload.value_json),
        }
        saved = self._repository.publish_bundle(bundle)
        CONFIG_CACHE.pop(f"active:{namespace}", None)
        self._audit.record_audit(
            operator_id=payload.operator_id,
            action="config_publish",
            resource_type="config_bundle",
            resource_id=f"{namespace}:{payload.version}",
            before_json=before,
            after_json=saved,
        )
        return saved

    def rollback(self, namespace: str, target_version: str, operator_id: str) -> JsonDict:
        before = self._repository.get_active_bundle(namespace) or {}
        bundle = self._repository.activate_version(namespace, target_version)
        if bundle is None:
            raise BusinessError(
                code="CONFIG_ROLLBACK_TARGET_NOT_FOUND",
                message=f"Rollback target not found: {namespace}:{target_version}",
                status_code=404,
            )

        CONFIG_CACHE.pop(f"active:{namespace}", None)
        self._audit.record_audit(
            operator_id=operator_id,
            action="config_rollback",
            resource_type="config_bundle",
            resource_id=f"{namespace}:{target_version}",
            before_json=before,
            after_json=bundle,
        )
        return bundle


class FallbackPolicyService:
    def today_level_fetch_failed(self, cached_level: JsonDict | None) -> JsonDict:
        if cached_level:
            return {**cached_level, "fallback": "cached_level"}
        return {
            "fallback": "default_offline_level",
            "level_id": "offline_daily",
            "level_version": "v1",
        }

    def ad_no_fill(self, ad_unit: str) -> JsonDict:
        return {
            "ad_unit": ad_unit,
            "action": "use_free_quota",
            "reason": "ad_no_fill",
        }

    def leaderboard_failed(self) -> JsonDict:
        return {
            "items": [],
            "fallback": "yesterday_or_placeholder",
            "main_flow_blocked": False,
        }
