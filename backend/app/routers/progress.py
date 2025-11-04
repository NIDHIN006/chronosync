from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from ..auth import get_current_user
from ..database import get_session
from ..models import User, DailyRecord, SleepReport, EmotionReport, CircadianReport

router = APIRouter()

@router.get("/history")
def history(session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    records = session.exec(select(DailyRecord).where(DailyRecord.user_id == current_user.id).order_by(DailyRecord.date.desc()).limit(30)).all()
    out = []
    for r in records:
        sleep = session.exec(select(SleepReport).where(SleepReport.record_id == r.id)).first()
        emo = session.exec(select(EmotionReport).where(EmotionReport.record_id == r.id)).first()
        circ = session.exec(select(CircadianReport).where(CircadianReport.record_id == r.id)).first()
        out.append({
            "date": r.date.isoformat(),
            "sleep_score": getattr(sleep, 'score', None),
            "emotion": getattr(emo, 'label', None),
            "chronotype": getattr(circ, 'chronotype', None),
        })
    return {"records": out}


