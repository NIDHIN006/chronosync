from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import auth, users, sleep, emotion, circadian, recommendations, plans, progress, sleep_file, fitbit

app = FastAPI(title="ChronoSync AI Chronobiology API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(sleep.router, prefix="/sleep", tags=["sleep"])
app.include_router(emotion.router, prefix="/emotion", tags=["emotion"])
app.include_router(circadian.router, prefix="/circadian", tags=["circadian"])
app.include_router(recommendations.router, prefix="/recommendations", tags=["recommendations"])
app.include_router(plans.router, prefix="/plans", tags=["plans"])
app.include_router(progress.router, prefix="/progress", tags=["progress"])
app.include_router(sleep_file.router, prefix="/sleep", tags=["sleep"])
app.include_router(fitbit.router, prefix="/fitbit", tags=["fitbit"])

@app.get("/")
def root():
    return {"status": "ok", "service": "ChronoSync API"}


