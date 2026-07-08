from fastapi import APIRouter

from services.api.app.modules.leaderboard.service import LeaderboardService, ReportCardService

router = APIRouter(tags=["leaderboard"])


@router.get("/api/v1/leaderboards/today")
def today_leaderboard() -> dict[str, object]:
    return {"data": LeaderboardService().query_public("today")}


@router.get("/api/v1/leaderboards/province")
def province_leaderboard(province: str) -> dict[str, object]:
    return {"data": LeaderboardService().query_public("today", province)}


@router.get("/api/v1/leaderboards/personal")
def personal_leaderboard(user_id: str) -> dict[str, object]:
    return {"data": LeaderboardService().personal(user_id)}


@router.get("/api/v1/share/report-card")
def report_card(user_id: str) -> dict[str, object]:
    return {"data": ReportCardService().get_report_card(user_id)}
