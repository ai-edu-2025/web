from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from routers import coach, code, generate, hint, quiz

app = FastAPI(title="AI Education Platform API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(quiz.router)
app.include_router(code.router)
app.include_router(hint.router)
app.include_router(coach.router)
app.include_router(generate.router)


@app.get("/health")
def health():
    return {"status": "ok"}
