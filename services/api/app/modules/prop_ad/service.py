from services.api.app.db.types import JsonDict, utc_now
from services.api.app.seeds.default_config import seed_ad_policy, seed_prop_policy

PROP_USAGE: dict[tuple[str, str, str], int] = {}
AD_USAGE: dict[tuple[str, str, str], int] = {}
REWARD_GRANTS: dict[str, JsonDict] = {}


class PropQuotaService:
    def consume(self, user_id: str, session_id: str, prop_type: str) -> JsonDict:
        policy = seed_prop_policy()
        key = (user_id, session_id, prop_type)
        used = PROP_USAGE.get(key, 0)
        allowed = used < int(policy["session_cap"])
        if allowed:
            PROP_USAGE[key] = used + 1
        return {
            "allowed": allowed,
            "used": PROP_USAGE.get(key, used),
            "session_cap": policy["session_cap"],
            "prop_type": prop_type,
        }


class AdQuotaService:
    def consume(self, user_id: str, date: str, ad_unit: str) -> JsonDict:
        policy = seed_ad_policy()
        key = (user_id, date, ad_unit)
        used = AD_USAGE.get(key, 0)
        allowed = used < int(policy["daily_cap"])
        if allowed:
            AD_USAGE[key] = used + 1
        return {
            "allowed": allowed,
            "used": AD_USAGE.get(key, used),
            "daily_cap": policy["daily_cap"],
            "ad_unit": ad_unit,
        }


class RewardGrantService:
    def handle_callback(
        self,
        request_id: str,
        user_id: str,
        session_id: str,
        ad_unit: str,
        completed: bool,
    ) -> JsonDict:
        existing = REWARD_GRANTS.get(request_id)
        if existing:
            return dict(existing)

        grant = {
            "request_id": request_id,
            "user_id": user_id,
            "session_id": session_id,
            "ad_unit": ad_unit,
            "completed": completed,
            "status": "granted" if completed else "rejected",
            "reward_type": "prop_quota" if completed else None,
            "created_at": utc_now().isoformat(),
        }
        REWARD_GRANTS[request_id] = grant
        return dict(grant)


class PropAdService:
    """Facade for prop and ad workflows."""
