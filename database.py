import aiosqlite
import datetime
from config import DATABASE_PATH

async def init_db():
    """Создаем таблицы при первом запуске"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        # Таблица пользователей
        await db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                telegram_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                vpn_key TEXT,
                subscription_end TEXT,
                is_active INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица платежей
        await db.execute('''
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER,
                payment_code TEXT UNIQUE,
                amount INTEGER,
                status TEXT DEFAULT 'pending',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                confirmed_at TEXT,
                FOREIGN KEY (telegram_id) REFERENCES users (telegram_id)
            )
        ''')
        
        await db.commit()

async def add_user(telegram_id: int, username: str, full_name: str):
    """Добавляем нового пользователя"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute('''
            INSERT OR IGNORE INTO users (telegram_id, username, full_name)
            VALUES (?, ?, ?)
        ''', (telegram_id, username, full_name))
        await db.commit()

async def get_user(telegram_id: int):
    """Получаем данные пользователя"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        async with db.execute(
            'SELECT * FROM users WHERE telegram_id = ?', 
            (telegram_id,)
        ) as cursor:
            return await cursor.fetchone()

async def update_subscription(telegram_id: int, vpn_key: str, days: int):
    """Обновляем подписку после оплаты"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        user = await get_user(telegram_id)
        
        # Если подписка еще активна - продлеваем от текущей даты окончания
        # Если нет - от сегодня
        if user and user[4]:  # subscription_end
            end_date = datetime.datetime.fromisoformat(user[4])
            if end_date > datetime.datetime.now():
                new_end = end_date + datetime.timedelta(days=days)
            else:
                new_end = datetime.datetime.now() + datetime.timedelta(days=days)
        else:
            new_end = datetime.datetime.now() + datetime.timedelta(days=days)
        
        await db.execute('''
            UPDATE users 
            SET vpn_key = ?, subscription_end = ?, is_active = 1
            WHERE telegram_id = ?
        ''', (vpn_key, new_end.isoformat(), telegram_id))
        await db.commit()
        return new_end

async def create_payment(telegram_id: int, payment_code: str, amount: int):
    """Создаем запись о платеже"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute('''
            INSERT INTO payments (telegram_id, payment_code, amount)
            VALUES (?, ?, ?)
        ''', (telegram_id, payment_code, amount))
        await db.commit()

async def get_payment(payment_code: str):
    """Получаем платеж по коду"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        async with db.execute(
            'SELECT * FROM payments WHERE payment_code = ?',
            (payment_code,)
        ) as cursor:
            return await cursor.fetchone()

async def confirm_payment(payment_code: str):
    """Подтверждаем платеж"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute('''
            UPDATE payments 
            SET status = 'completed', confirmed_at = CURRENT_TIMESTAMP
            WHERE payment_code = ?
        ''', (payment_code,))
        await db.commit()

async def get_pending_payments():
    """Получаем все ожидающие платежи (для админа)"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        async with db.execute('''
            SELECT p.payment_code, p.amount, p.created_at, 
                   u.full_name, u.username, p.telegram_id
            FROM payments p
            JOIN users u ON p.telegram_id = u.telegram_id
            WHERE p.status = 'pending'
            ORDER BY p.created_at ASC
        ''') as cursor:
            return await cursor.fetchall()

async def get_all_users():
    """Получаем всех пользователей (для админа)"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        async with db.execute(
            'SELECT * FROM users ORDER BY created_at DESC'
        ) as cursor:
            return await cursor.fetchall()

async def get_expiring_soon():
    """Получаем пользователей, у которых подписка истекает через 3 дня"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        target = (datetime.datetime.now() + datetime.timedelta(days=3)).isoformat()
        today = datetime.datetime.now().isoformat()
        async with db.execute('''
            SELECT * FROM users 
            WHERE subscription_end BETWEEN ? AND ?
            AND is_active = 1
        ''', (today, target)) as cursor:
            return await cursor.fetchall()
