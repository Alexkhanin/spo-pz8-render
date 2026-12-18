# ПЗ 8 СПО

Служба заявок

Для Windows и Python 3.10 или новее. Откройте PowerShell рядом с manage.py:
```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python manage.py migrate
.\.venv\Scripts\python manage.py seed_demo
.\.venv\Scripts\python manage.py collectstatic --noinput
.\.venv\Scripts\python manage.py runserver
```
Откройте http://127.0.0.1:8000/. Для локальной демонстрации есть student1, methodist и admin с паролем Student-Lab-20. Команда seed_demo предназначена для локального режима. Для отдельной установки создайте администратора командой createsuperuser.

## Документация
[Устройство](docs/architecture.md) · [Модели](docs/database.md) · [REST API](docs/api.md) · [Облачный запуск](docs/deployment.md) · [Диагностика](docs/troubleshooting.md)

Проверка: войдите, откройте /workspace/, создайте запись, откройте её карточку, затем обновите страницу. Команда python manage.py test desk проверяет переходы, права, транзакции и фильтры.
