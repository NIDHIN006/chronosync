from fastapi import APIRouter, Depends
from sqlmodel import Session
from ..auth import get_current_user
from ..database import get_session
from ..models import User, Recommendation

router = APIRouter()

@router.post("/generate")
def generate(session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    # Placeholder: personalize based on chronotype and recent reports
    content = "Aim for consistent bedtime, morning light exposure, and reduced evening screens."
    rec = Recommendation(user_id=current_user.id, content=content)
    session.add(rec)
    session.commit()
    return {"recommendation": content}


