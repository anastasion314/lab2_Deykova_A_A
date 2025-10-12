Создание виртуального окружения (Windows)
python -m venv venv
.\venv\Scripts\Activate.ps1

Установка зависимостей
pip install -r requirements.txt

Запуск миграций
alembic upgrade head

Запуск сервера
uvicorn app.main:app --reload

Примеры использования API
# Верифицированный автор
$user1 = @{
    name = "Иван Петров"
    email = "ivan@example.com"
    is_verified_author = $true
} | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:8000/users/" -Method POST -Body $user1 -ContentType "application/json"

# Обычный пользователь
$user2 = @{
    name = "Мария Сидорова"
    email = "maria@example.com"
    is_verified_author = $false
} | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:8000/users/" -Method POST -Body $user2 -ContentType "application/json"
