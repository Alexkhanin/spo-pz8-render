# REST API
Доступ к перечисленным операциям требует сеанса вошедшего пользователя. Для записывающих запросов передаётся X-CSRFToken. Без входа возможен 403, для чужого ID возвращается 404. Ошибочные данные дают 400. В примерах id условны.

| Метод и путь | Вход | Результат |
|---|---|---|
| GET /api/categories/ | без тела | 200, массив объектов id, name, stock |
| GET /api/categories/1/ | id в пути | 200, одна категория, 404 при отсутствии |
| GET /api/tickets/ | search, status, category, ordering | 200, массив собственных записей |
| POST /api/tickets/ | {"title":"Проверка комплекта","category":1} | 201, новая запись в состоянии new |
| GET /api/tickets/5/ | id | 200, поля записи |
| PATCH /api/tickets/5/ | {"title":"Выдача комплекта"} | 200, запись с изменённым названием |
| PUT /api/tickets/5/ | title, category и обновляемые поля | 200, обновлённая запись |
| POST /api/tickets/5/transition/ | {"status":"progress"} | 200, изменённый статус, новое событие; запрещённый переход даёт 400 |
| GET /api/tickets/5/history/ | без тела | 200, список action, occurred_at, actor__username |
| DELETE /api/tickets/5/ | без тела | 204, пустой ответ |
| GET /healthz/ | доступен гостю | 200, {"status":"ok"} после SELECT 1 |

Пример результата POST: {"id":5,"title":"Проверка комплекта","description":"","category":1,"category_name":"Проекторы","status":"new","created_at":"2026-12-18T10:00:00+03:00"}. Для пустой выборки список равен []. Попытка перейти из new сразу в done даёт 400. В Network после изменения видны успешный ответ и последующий GET.
