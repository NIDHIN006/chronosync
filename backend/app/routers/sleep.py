from typing import List
from fastapi import APIRouter, Depends
from sqlmodel import Session
from ..auth import get_current_user
from ..database import get_session
from ..models import User, DailyRecord, SleepReport
from ..services.sleep import predict_sleep_stage

router = APIRouter()

@router.post("/analyze")
def analyze_sleep(signal: List[float], session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    label = predict_sleep_stage(__import__('numpy').array(signal, dtype='float32'))
    # Simple scoring heuristic placeholder
    score = 60.0 + (10.0 if label in (2, 3) else 0.0)
    record = DailyRecord(user_id=current_user.id)
    session.add(record)
    session.commit()
    session.refresh(record)
    report = SleepReport(record_id=record.id, score=score, metrics_json="{}")
    session.add(report)
    session.commit()
    return {"sleep_stage": int(label), "score": score, "record_id": record.id}


