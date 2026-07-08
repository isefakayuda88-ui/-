from services.api.app.db.types import JsonDict, new_id, utc_now
from services.api.app.modules.risk.service import GhostLimitService

LEADERBOARD_SCORES: list[JsonDict] = []


class LeaderboardService:
    def write_score(
        self,
        user_id: str,
        session_id: str,
        score: int,
        elapsed_ms: int,
        verified: bool,
        province: str | None,
        board_type: str,
    ) -> JsonDict:
        ghosted = GhostLimitService().is_ghosted(user_id)
        entry = {
            "score_id": new_id(),
            "user_id": user_id,
            "session_id": session_id,
            "score": score,
            "elapsed_ms": elapsed_ms,
            "verified": verified,
            "ghosted": ghosted,
            "province": province,
            "board_type": board_type,
            "rank_date": utc_now().date().isoformat(),
            "created_at": utc_now().isoformat(),
        }
        LEADERBOARD_SCORES.append(entry)
        entry["ranked"] = verified and not ghosted
        return dict(entry)

    def query_public(self, board_type: str = "today", province: str | None = None) -> JsonDict:
        items = [
            item
            for item in LEADERBOARD_SCORES
            if item["board_type"] == board_type
            and item["verified"] is True
            and item["ghosted"] is False
            and (province is None or item["province"] == province)
        ]
        items.sort(key=lambda item: (-int(item["score"]), int(item["elapsed_ms"])))
        return {"items": items[:100], "board_type": board_type, "province": province}

    def personal(self, user_id: str) -> JsonDict:
        items = [item for item in LEADERBOARD_SCORES if item["user_id"] == user_id]
        return {"items": items, "user_id": user_id}


class ReportCardService:
    def get_report_card(self, user_id: str) -> JsonDict:
        personal = LeaderboardService().personal(user_id)["items"]
        best = max(personal, key=lambda item: item["score"], default=None)
        return {
            "user_id": user_id,
            "title": "今日闯关战报",
            "province": best.get("province") if best else None,
            "score": best.get("score") if best else 0,
            "surpass_percent": 0 if best is None else 80,
            "template_id": "daily_report_v1",
            "copy": "今日成绩已生成",
        }
