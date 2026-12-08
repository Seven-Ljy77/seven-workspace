from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.project_routers import router as project_router
from app.routers.auth_routers import router as auth_router
from app.routers.note_routers import router as note_router
from app.routers.essay_routers import router as essay_router

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(project_router)
app.include_router(auth_router)
app.include_router(note_router)
app.include_router(essay_router)