from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode
import requests

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from ..auth import get_current_user
from ..database import get_session
from ..models import User, OAuthToken, DailyRecord, SleepReport
from ..settings import settings

router = APIRouter()

FITBIT_AUTH_URL = "https://www.fitbit.com/oauth2/authorize"
FITBIT_TOKEN_URL = "https://api.fitbit.com/oauth2/token"
FITBIT_API_BASE = "https://api.fitbit.com/1.2/user/-"

SCOPES = [
    "sleep",
    "heartrate",
    "activity",
    "profile"
]

@router.get("/connect")
def connect(current_user: User = Depends(get_current_user)):
    if not settings.FITBIT_CLIENT_ID:
        raise HTTPException(status_code=400, detail="FITBIT_CLIENT_ID not configured")
    params = {
        "response_type": "code",
        "client_id": settings.FITBIT_CLIENT_ID,
        "redirect_uri": settings.FITBIT_REDIRECT_URI,
        "scope": " ".join(SCOPES),
        "expires_in": "604800",
        "prompt": "consent"
    }
    return {"auth_url": f"{FITBIT_AUTH_URL}?{urlencode(params)}"}

@router.get("/callback")
def callback(code: str, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    if not (settings.FITBIT_CLIENT_ID and settings.FITBIT_CLIENT_SECRET):
        raise HTTPException(status_code=400, detail="Fitbit client not configured")
    data = {
        "client_id": settings.FITBIT_CLIENT_ID,
        "grant_type": "authorization_code",
        "redirect_uri": settings.FITBIT_REDIRECT_URI,
        "code": code,
    }
    auth = (settings.FITBIT_CLIENT_ID, settings.FITBIT_CLIENT_SECRET)
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    resp = requests.post(FITBIT_TOKEN_URL, data=data, headers=headers, auth=auth)
    if resp.status_code != 200:
        raise HTTPException(status_code=400, detail=f"Token exchange failed: {resp.text}")
    tok = resp.json()
    expires_at = datetime.now(timezone.utc) + timedelta(seconds=int(tok.get("expires_in", 28800)))

    existing = session.exec(select(OAuthToken).where(OAuthToken.user_id == current_user.id, OAuthToken.provider == "fitbit")).first()
    if existing:
        existing.access_token = tok["access_token"]
        existing.refresh_token = tok.get("refresh_token", existing.refresh_token)
        existing.expires_at = expires_at
    else:
        existing = OAuthToken(
            user_id=current_user.id,
            provider="fitbit",
            access_token=tok["access_token"],
            refresh_token=tok.get("refresh_token", ""),
            expires_at=expires_at,
        )
        session.add(existing)
    session.commit()
    return {"status": "connected"}

def _ensure_token(session: Session, user_id: int) -> OAuthToken:
    tok = session.exec(select(OAuthToken).where(OAuthToken.user_id == user_id, OAuthToken.provider == "fitbit")).first()
    if not tok:
        raise HTTPException(status_code=400, detail="Fitbit not connected")
    if tok.expires_at <= datetime.now(timezone.utc) + timedelta(seconds=60):
        # refresh
        data = {
            "grant_type": "refresh_token",
            "refresh_token": tok.refresh_token,
        }
        auth = (settings.FITBIT_CLIENT_ID, settings.FITBIT_CLIENT_SECRET)
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        resp = requests.post(FITBIT_TOKEN_URL, data=data, headers=headers, auth=auth)
        if resp.status_code != 200:
            raise HTTPException(status_code=400, detail=f"Refresh failed: {resp.text}")
        data = resp.json()
        tok.access_token = data["access_token"]
        tok.refresh_token = data.get("refresh_token", tok.refresh_token)
        tok.expires_at = datetime.now(timezone.utc) + timedelta(seconds=int(data.get("expires_in", 28800)))
        session.add(tok)
        session.commit()
    return tok

@router.get("/sleep/latest")
def fetch_latest_sleep(session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    tok = _ensure_token(session, current_user.id)
    headers = {"Authorization": f"Bearer {tok.access_token}"}
    # Get today's sleep logs (Fitbit v1.2)
    resp = requests.get(f"{FITBIT_API_BASE}/sleep/date/today.json", headers=headers)
    if resp.status_code != 200:
        raise HTTPException(status_code=400, detail=f"Fitbit API error: {resp.text}")
    data = resp.json()
    # Persist a simple record for progress; detailed parsing can be added later
    record = DailyRecord(user_id=current_user.id)
    session.add(record)
    session.commit()
    session.refresh(record)
    # If mainSleep exists, map minutesAsleep/WASO to score heuristic
    main = None
    if isinstance(data.get('sleep'), list) and data['sleep']:
        main = max(data['sleep'], key=lambda x: x.get('minutesAsleep', 0))
    score = None
    if main:
        minutes_asleep = float(main.get('minutesAsleep', 0))
        waso = float(main.get('wakeCount', 0)) * 5.0  # rough placeholder
        score = max(0.0, min(100.0, (minutes_asleep / 480.0) * 100.0 - waso))
        report = SleepReport(record_id=record.id, score=score, metrics_json=str(main))
        session.add(report)
        session.commit()
    return {"record_id": record.id, "raw": data, "score": score}


