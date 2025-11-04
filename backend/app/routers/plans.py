from typing import Dict
from fastapi import APIRouter, Depends
from sqlmodel import Session
from ..auth import get_current_user
from ..database import get_session
from ..models import User, DailyRecord, DailyPlan
import json

router = APIRouter()

@router.post("/generate")
def generate_plan(session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    plan = {
        "wake_time": "07:00",
        "morning_light": "15 min outdoor light",
        "exercise": "30 min moderate (17:00)",
        "caffeine_cutoff": "14:00",
        "wind_down": "22:00",
        "bed_time": "23:00",
    }
    record = DailyRecord(user_id=current_user.id)
    session.add(record)
    session.commit()
    session.refresh(record)
    dp = DailyPlan(record_id=record.id, plan_json=json.dumps(plan))
    session.add(dp)
    session.commit()
    return {"record_id": record.id, "plan": plan}


