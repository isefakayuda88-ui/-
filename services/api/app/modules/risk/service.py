from services.api.app.db.types import JsonDict, utc_now
from services.api.app.seeds.default_config import seed_risk_policy

GHOSTED_USERS: dict[str, JsonDict] = {}
RISK_CASES: list[JsonDict] = []


class RiskService:
    def evaluate(self, user_id: str, signals: JsonDict) -> JsonDict:
        thresholds = seed_risk_policy()["threshold_json"]
        risk_score = 0.0
        reasons: list[str] = []

        if signals.get("min_click_interval_ms", 9999) < thresholds["min_click_interval_ms"]:
            risk_score += 0.4
            reasons.append("fast_click")
        if signals.get("invalid_clicks", 0) > thresholds["max_invalid_clicks"]:
            risk_score += 0.4
            reasons.append("invalid_clicks")
        if signals.get("duplicate_submit", False):
            risk_score += 0.2
            reasons.append("duplicate_submit")

        case = {
            "user_id": user_id,
            "risk_score": risk_score,
            "reason_code": ",".join(reasons) or "none",
            "status": "open" if risk_score > 0 else "clear",
            "created_at": utc_now().isoformat(),
        }
        RISK_CASES.append(case)
        return case


class GhostLimitService:
    def apply(self, user_id: str, reason_code: str) -> JsonDict:
        record = {
            "user_id": user_id,
            "reason_code": reason_code,
            "active": True,
            "applied_at": utc_now().isoformat(),
            "released_at": None,
        }
        GHOSTED_USERS[user_id] = record
        return dict(record)

    def is_ghosted(self, user_id: str) -> bool:
        return bool(GHOSTED_USERS.get(user_id, {}).get("active"))
