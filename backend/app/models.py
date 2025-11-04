from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field, Relationship

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    hashed_password: str
    full_name: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    records: list["DailyRecord"] = Relationship(back_populates="user")

class DailyRecord(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    date: datetime = Field(default_factory=datetime.utcnow)
    notes: Optional[str] = None

    user: Optional[User] = Relationship(back_populates="records")
    sleep_report: Optional["SleepReport"] = Relationship(back_populates="record")
    emotion_report: Optional["EmotionReport"] = Relationship(back_populates="record")
    circadian_report: Optional["CircadianReport"] = Relationship(back_populates="record")
    plan: Optional["DailyPlan"] = Relationship(back_populates="record")

class SleepReport(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    record_id: int = Field(foreign_key="dailyrecord.id")
    score: float
    total_sleep_minutes: Optional[int] = None
    rem_minutes: Optional[int] = None
    deep_minutes: Optional[int] = None
    light_minutes: Optional[int] = None
    wake_minutes: Optional[int] = None
    metrics_json: Optional[str] = None

    record: Optional[DailyRecord] = Relationship(back_populates="sleep_report")

class EmotionReport(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    record_id: int = Field(foreign_key="dailyrecord.id")
    label: str
    confidence: Optional[float] = None
    metrics_json: Optional[str] = None

    record: Optional[DailyRecord] = Relationship(back_populates="emotion_report")

class CircadianReport(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    record_id: int = Field(foreign_key="dailyrecord.id")
    mesor: float
    amplitude: float
    acrophase: float
    rmse: float
    chronotype: str

    record: Optional[DailyRecord] = Relationship(back_populates="circadian_report")

class Recommendation(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    date: datetime = Field(default_factory=datetime.utcnow)
    content: str

class DailyPlan(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    record_id: int = Field(foreign_key="dailyrecord.id")
    plan_json: str
    record: Optional[DailyRecord] = Relationship(back_populates="plan")

class OAuthToken(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    provider: str = Field(default="fitbit")
    access_token: str
    refresh_token: str
    expires_at: datetime


