# Архитектура
Браузер → HTTPS → Gunicorn → Django → DRF → Django ORM → PostgreSQL.
Ответ идёт обратно в формате JSON. JavaScript обновляет список и карточку. Статика → WhiteNoise → каталог staticfiles. При локальной разработке используются runserver и SQLite.
config/ — настройки, маршруты и WSGI. campus/ — профиль и локальная команда подготовки данных. desk/ — бизнес-модели, сериализаторы, представления и тесты. templates/desk/ — рабочая область, формы и фильтры. static/desk.js — запросы fetch и управление состоянием. migrations/ содержит переходы структуры базы.
