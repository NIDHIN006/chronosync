from typing import List
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, field_validator
from sqlmodel import Session
from ..auth import get_current_user
from ..database import get_session
from ..models import User, DailyRecord, CircadianReport
from ..services.circadian import analyze_circadian

router = APIRouter()

class CircadianRequest(BaseModel):
    timestamps: List[str]
    activity: List[float]

    @field_validator('timestamps')
    @classmethod
    def non_empty_ts(cls, v):
        if not v:
            raise ValueError('timestamps must not be empty')
        return v

    @field_validator('activity')
    @classmethod
    def non_empty_act(cls, v):
        if not v:
            raise ValueError('activity must not be empty')
        return v

@router.post("/analyze")
def analyze(payload: CircadianRequest, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    if len(payload.timestamps) != len(payload.activity):
        raise HTTPException(status_code=400, detail="timestamps and activity lengths must match")
    res = analyze_circadian(payload.timestamps, payload.activity)
    record = DailyRecord(user_id=current_user.id)
    session.add(record)
    session.commit()
    session.refresh(record)
    report = CircadianReport(
        record_id=record.id,
        mesor=res["mesor"],
        amplitude=res["amplitude"],
        acrophase=res["acrophase"],
        rmse=res["rmse"],
        chronotype=res["chronotype"],
    )
    session.add(report)
    session.commit()
    return {"record_id": record.id, **res}


