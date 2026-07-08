from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

JsonDict = dict[str, Any]


def utc_now() -> datetime:
    return datetime.now(UTC)


def new_id() -> str:
    return uuid4().hex
