from datetime import datetime

from sqlalchemy import JSON, Column
from sqlmodel import Field, SQLModel

from services.api.app.db.types import JsonDict, new_id, utc_now


class UserProfile(SQLModel, table=True):
    __tablename__ = "user_profile"

    user_id: str = Field(default_factory=new_id, primary_key=True)
    display_name: str | None = None
    avatar_url: str | None = None
    province: str | None = None
    profile_json: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class AuthIdentity(SQLModel, table=True):
    __tablename__ = "auth_identity"

    identity_id: str = Field(default_factory=new_id, primary_key=True)
    user_id: str = Field(foreign_key="user_profile.user_id", index=True)
    provider: str = Field(index=True)
    provider_subject: str = Field(index=True)
    union_id: str | None = None
    credential_hash: str | None = None
    created_at: datetime = Field(default_factory=utc_now)


class ProvinceAttribution(SQLModel, table=True):
    __tablename__ = "province_attribution"

    attribution_id: str = Field(default_factory=new_id, primary_key=True)
    user_id: str = Field(foreign_key="user_profile.user_id", index=True)
    province: str = Field(index=True)
    province_source: str = Field(index=True)
    source_confidence: float = Field(default=0.0)
    evidence_json: JsonDict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    updated_at: datetime = Field(default_factory=utc_now)
