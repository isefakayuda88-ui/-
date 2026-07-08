import json
from copy import deepcopy
from hashlib import sha256

from services.api.app.db.types import JsonDict, utc_now
from services.api.app.seeds.default_config import seed_all_config


def checksum_payload(payload: JsonDict) -> str:
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return sha256(raw.encode("utf-8")).hexdigest()


def default_gameplay_bundle() -> JsonDict:
    value_json = seed_all_config()
    schema_json = {
        "type": "object",
        "required": ["rule_profile", "state_transition", "prop_policy", "ad_policy", "risk_policy"],
        "properties": {
            "rule_profile": {"type": "object"},
            "state_transition": {"type": "array"},
            "prop_policy": {"type": "object"},
            "ad_policy": {"type": "object"},
            "risk_policy": {"type": "object"},
        },
    }
    return {
        "namespace": "gameplay",
        "schema_json": schema_json,
        "value_json": value_json,
        "version": "v1",
        "status": "active",
        "gray_rule": {},
        "effective_at": utc_now().isoformat(),
        "rollback_from": None,
        "checksum": checksum_payload(value_json),
    }


CONFIG_HISTORY: dict[str, dict[str, JsonDict]] = {"gameplay": {"v1": default_gameplay_bundle()}}
ACTIVE_VERSION: dict[str, str] = {"gameplay": "v1"}


class ConfigRepository:
    def get_active_bundle(self, namespace: str) -> JsonDict | None:
        active_version = ACTIVE_VERSION.get(namespace)
        if active_version is None:
            return None
        bundle = CONFIG_HISTORY.get(namespace, {}).get(active_version)
        return deepcopy(bundle) if bundle else None

    def get_bundle_version(self, namespace: str, version: str) -> JsonDict | None:
        bundle = CONFIG_HISTORY.get(namespace, {}).get(version)
        return deepcopy(bundle) if bundle else None

    def publish_bundle(self, bundle: JsonDict) -> JsonDict:
        namespace = str(bundle["namespace"])
        version = str(bundle["version"])
        CONFIG_HISTORY.setdefault(namespace, {})[version] = deepcopy(bundle)
        ACTIVE_VERSION[namespace] = version
        return deepcopy(bundle)

    def activate_version(self, namespace: str, version: str) -> JsonDict | None:
        bundle = CONFIG_HISTORY.get(namespace, {}).get(version)
        if bundle is None:
            return None
        ACTIVE_VERSION[namespace] = version
        return deepcopy(bundle)
