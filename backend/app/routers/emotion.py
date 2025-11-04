from typing import List
from fastapi import APIRouter, Depends
from sqlmodel import Session
from ..auth import get_current_user
from ..database import get_session
from ..models import User, DailyRecord, EmotionReport
from ..services.emotion import predict_emotion

router = APIRouter()

@router.post("/analyze")
def analyze_emotion(window: List[List[float]], session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    import numpy as np
    arr = np.array(window, dtype="float32")
    label, conf = predict_emotion(arr)
    record = DailyRecord(user_id=current_user.id)
    session.add(record)
    session.commit()
    session.refresh(record)
    report = EmotionReport(record_id=record.id, label=str(label), confidence=conf)
    session.add(report)
    session.commit()
    return {"label": label, "confidence": conf, "record_id": record.id}


