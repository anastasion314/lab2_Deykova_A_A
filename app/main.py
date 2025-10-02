from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import json

app = FastAPI(
    title="Blog API",
    description="Simple blog with users, news and comments",
    version="1.0.0"
)

# Добавляем CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Кастомный JSON response для кириллицы
class UTF8JSONResponse(JSONResponse):
    def render(self, content: any) -> bytes:
        return json.dumps(
            content,
            ensure_ascii=False,
            allow_nan=False,
            indent=None,
            separators=(",", ":"),
        ).encode("utf-8")

@app.get("/", response_class=UTF8JSONResponse)
def read_root():
    return {"message": "Blog API работает! Перейдите на /docs для документации API"}

@app.get("/health", response_class=UTF8JSONResponse)
def health_check():
    return {"status": "healthy", "message": "Сервер работает корректно"}

from .routes import router
app.include_router(router, prefix="/api")