from fastapi import FastAPI
from app.database.session import engine
from app.database.base_class import Base
from app.api.endpoints import users, news, comments

# Создаем таблицы
Base.metadata.create_all(bind=engine)

app = FastAPI(title="News CRUD API", version="1.0.0")

# Подключаем роутеры
app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(news.router, prefix="/news", tags=["news"])
app.include_router(comments.router, prefix="/comments", tags=["comments"])

@app.get("/")
def read_root():
    return {"message": "News CRUD API is running"}