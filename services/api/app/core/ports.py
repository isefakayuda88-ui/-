from dataclasses import dataclass
from typing import Any, Protocol, runtime_checkable


@dataclass(frozen=True)
class WechatAuthResult:
    openid: str
    unionid: str | None
    session_key: str


@dataclass(frozen=True)
class AdRewardResult:
    request_id: str
    completed: bool
    raw_payload: dict[str, Any]


@runtime_checkable
class WechatAuthPort(Protocol):
    def exchange_code(self, code: str) -> WechatAuthResult:
        """Exchange a WeChat login code through an adapter."""


@runtime_checkable
class WechatAdPort(Protocol):
    def verify_reward(self, request_id: str, payload: dict[str, Any]) -> AdRewardResult:
        """Verify rewarded-ad completion through an adapter."""


@runtime_checkable
class OpenDataPort(Protocol):
    def push_friend_rank_snapshot(self, user_id: str, payload: dict[str, Any]) -> None:
        """Send friend leaderboard data to the WeChat open data domain adapter."""


@runtime_checkable
class ObjectStoragePort(Protocol):
    def put_object(self, key: str, body: bytes, content_type: str) -> str:
        """Store an object and return its URI."""

    def get_object(self, key: str) -> bytes:
        """Read an object by key."""


@runtime_checkable
class QueuePort(Protocol):
    def enqueue(
        self,
        topic: str,
        payload: dict[str, Any],
        idempotency_key: str | None = None,
    ) -> str:
        """Publish a worker job without exposing the concrete queue SDK."""
