import aiosqlite
import os

DB_PATH = os.getenv("DB_PATH", "mahaon_bot.db")

_db: aiosqlite.Connection = None


async def get_db() -> aiosqlite.Connection:
    global _db
    if _db is None:
        _db = await aiosqlite.connect(DB_PATH)
        _db.row_factory = aiosqlite.Row
    return _db


async def close_pool():
    global _db
    if _db:
        await _db.close()
        _db = None


async def init_db():
    db = await get_db()
    
    # Таблица заявок
    await db.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id      INTEGER NOT NULL,
            name             TEXT    NOT NULL,
            lastname         TEXT    NOT NULL,
            namechildren     TEXT    NOT NULL,
            lastnamechildren TEXT    NOT NULL,
            phone            TEXT    NOT NULL,
            email            TEXT    NOT NULL DEFAULT 'Не указан',
            created_at       TEXT    NOT NULL DEFAULT (datetime('now')),
            updated_at       TEXT    NOT NULL DEFAULT (datetime('now'))
        );
    """)
    
    # Таблица для вызовов оператора 
    await db.execute("""
        CREATE TABLE IF NOT EXISTS operator_calls (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL UNIQUE,
            status      TEXT    NOT NULL DEFAULT 'pending',
            called_at  TEXT    NOT NULL DEFAULT (datetime('now')),
            updated_at  TEXT    NOT NULL DEFAULT (datetime('now'))
        );
    """)
    
    await db.commit()


async def get_applications(telegram_id: int) -> list:
    """Возвращает все заявки пользователя."""
    db = await get_db()
    async with db.execute(
        "SELECT * FROM applications WHERE telegram_id = ? ORDER BY id",
        (telegram_id,)
    ) as cursor:
        return await cursor.fetchall()


async def get_application_by_id(app_id: int):
    """Возвращает одну заявку по id."""
    db = await get_db()
    async with db.execute(
        "SELECT * FROM applications WHERE id = ?", (app_id,)
    ) as cursor:
        return await cursor.fetchone()


async def add_application(telegram_id: int, data: dict):
    """Создаёт новую заявку."""
    db = await get_db()
    await db.execute("""
        INSERT INTO applications
            (telegram_id, name, lastname, namechildren, lastnamechildren, phone, email)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """,
        (
            telegram_id,
            data["name"],
            data["lastname"],
            data["namechildren"],
            data["lastnamechildren"],
            data["phone"],
            data.get("email", "Не указан"),
        )
    )
    await db.commit()


async def update_application(app_id: int, data: dict):
    """Обновляет существующую заявку по id."""
    db = await get_db()
    await db.execute("""
        UPDATE applications SET
            name             = ?,
            lastname         = ?,
            namechildren     = ?,
            lastnamechildren = ?,
            phone            = ?,
            email            = ?,
            updated_at       = datetime('now')
        WHERE id = ?
    """,
        (
            data["name"],
            data["lastname"],
            data["namechildren"],
            data["lastnamechildren"],
            data["phone"],
            data.get("email", "Не указан"),
            app_id,
        )
    )
    await db.commit()


async def delete_application_by_id(app_id: int):
    """Удаляет одну заявку по id."""
    db = await get_db()
    await db.execute("DELETE FROM applications WHERE id = ?", (app_id,))
    await db.commit()


async def delete_all_applications(telegram_id: int):
    """Удаляет все заявки пользователя."""
    db = await get_db()
    await db.execute("DELETE FROM applications WHERE telegram_id = ?", (telegram_id,))
    await db.commit()


async def get_operator_call(user_id: int):
    """Получить активный вызов оператора для пользователя."""
    db = await get_db()
    async with db.execute(
        "SELECT * FROM operator_calls WHERE user_id = ? AND status = 'pending' ORDER BY id DESC LIMIT 1",
        (user_id,)
    ) as cursor:
        return await cursor.fetchone()


async def set_operator_call(user_id: int, status: str = 'pending'):
    db = await get_db()
    await db.execute("""
        INSERT INTO operator_calls (user_id, status, called_at, updated_at)
        VALUES (?, ?, datetime('now'), datetime('now'))
        ON CONFLICT(user_id) DO UPDATE SET
            status = excluded.status,
            called_at = datetime('now'),
            updated_at = datetime('now')
    """, (user_id, status))
    await db.commit()


async def close_operator_call(user_id: int):
    """Закрыть вызов оператора (изменить статус на 'closed')."""
    db = await get_db()
    await db.execute("""
        UPDATE operator_calls 
        SET status = 'closed', updated_at = datetime('now')
        WHERE user_id = ?
    """, (user_id,))
    await db.commit()