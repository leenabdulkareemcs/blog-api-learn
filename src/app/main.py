from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.database import engine
from app.models.blog import Base
from app.routes.blog import router as blog_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Blog API")

app.include_router(blog_router)

app.mount("/", StaticFiles(directory="static", html=True), name="static")
