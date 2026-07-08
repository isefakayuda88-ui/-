from dataclasses import dataclass


@dataclass(frozen=True)
class RedisKeySpec:
    pattern: str
    ttl_seconds: int | None
    lifecycle: str


REDIS_KEY_SPECS: dict[str, RedisKeySpec] = {
    "today_level": RedisKeySpec(
        pattern="today_level:{date}:{segment}",
        ttl_seconds=26 * 60 * 60,
        lifecycle="Daily level cache expires after the next activation window.",
    ),
    "rank": RedisKeySpec(
        pattern="rank:{date}:{board_type}",
        ttl_seconds=8 * 24 * 60 * 60,
        lifecycle="Leaderboard cache lives through weekly operational review.",
    ),
    "ad_quota": RedisKeySpec(
        pattern="ad_quota:{user_id}:{date}",
        ttl_seconds=30 * 60 * 60,
        lifecycle="Daily quota expires after local day rollover buffer.",
    ),
    "idempotency": RedisKeySpec(
        pattern="idempotency:{request_id}",
        ttl_seconds=7 * 24 * 60 * 60,
        lifecycle="Duplicate submit guard retained for replay and reward windows.",
    ),
    "config": RedisKeySpec(
        pattern="config:{namespace}:{version}",
        ttl_seconds=None,
        lifecycle="Versioned config is evicted only after config history retention.",
    ),
}


def today_level_key(date: str, segment: str) -> str:
    return REDIS_KEY_SPECS["today_level"].pattern.format(date=date, segment=segment)


def rank_key(date: str, board_type: str) -> str:
    return REDIS_KEY_SPECS["rank"].pattern.format(date=date, board_type=board_type)


def ad_quota_key(user_id: str, date: str) -> str:
    return REDIS_KEY_SPECS["ad_quota"].pattern.format(user_id=user_id, date=date)


def idempotency_key(request_id: str) -> str:
    return REDIS_KEY_SPECS["idempotency"].pattern.format(request_id=request_id)


def config_key(namespace: str, version: str) -> str:
    return REDIS_KEY_SPECS["config"].pattern.format(namespace=namespace, version=version)
