from services.api.app.core.request_context import get_trace_id
from services.api.app.modules.leaderboard.service import LeaderboardService


def daily_level_activation_job(target_date: str) -> dict[str, object]:
    return {
        "job": "daily_level_activation",
        "date": target_date,
        "status": "succeeded",
        "trace_id": get_trace_id(),
    }


def leaderboard_snapshot_job(target_date: str) -> dict[str, object]:
    snapshot = LeaderboardService().query_public("today")
    return {
        "job": "leaderboard_snapshot",
        "date": target_date,
        "status": "succeeded",
        "trace_id": get_trace_id(),
        "count": len(snapshot["items"]),
    }
