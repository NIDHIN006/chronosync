from fastapi import APIRouter, Depends
from sqlmodel import Session
from ..auth import get_current_user
from ..database import get_session
from ..models import User

router = APIRouter()

@router.get("/me")
def me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
    }


