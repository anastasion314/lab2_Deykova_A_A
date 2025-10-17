import uvicorn
from app.main import app

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",  # Доступ с любого IP
        port=8000,       # Порт
        reload=True,     # Автоматическая перезагрузка при изменениях
        log_level="info" # Уровень логирования
    )