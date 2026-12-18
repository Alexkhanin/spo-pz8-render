# Связи
User (id, username) 1 → N Ticket (id, owner_id, category_id, title, description, status, created_at).
Category (id, name, stock) 1 → N Ticket. Ticket 1 → N Event (id, ticket_id, actor_id, action, occurred_at). User 1 → N Event. Категорию с существующими записями удалить нельзя. События удаляются вместе с основной записью.
Начальное состояние new. Разрешены new → progress → done. События пишутся в той же транзакции. В варианте пункта выдачи получение уменьшает доступный остаток, возврат увеличивает. Выданное оборудование требуется вернуть перед удалением.
