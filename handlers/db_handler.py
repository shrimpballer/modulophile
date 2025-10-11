import aiosqlite
from typing import Optional, Union

class DBHandler:
    def __init__(self, db_path: str):
        self.db_path = db_path
        if not db_path.endswith('.db'):
            raise ValueError("Database path must end with '.db'")
        self.conn: Optional[aiosqlite.Connection] = None
        
    async def create_tables(self):
        async with await self.connect() as conn:
            await conn.execute("""
CREATE TABLE IF NOT EXISTS warnings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    guild_id INTEGER NOT NULL,
    reason TEXT NOT NULL,
    moderator_id INTEGER NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
            """)
            await conn.commit()

    async def connect(self):
        if self.conn is None:
            self.conn = await aiosqlite.connect(self.db_path)
        return self.conn
    async def close(self):
        if self.conn:
            await self.conn.close()
            self.conn = None

    async def execute(self, query: str, params: Optional[Union[tuple, list]] = None):
        async with await self.connect() as conn:
            async with conn.execute(query, params or ()) as cursor:
                await conn.commit()
                return cursor
    
    async def insert_warning(
        self, user_id: int, guild_id: int, reason: str, moderator_id: int
    ):
        query = """
        INSERT INTO warnings (user_id, guild_id, reason, moderator_id)
        VALUES (?, ?, ?, ?)
        """
        await self.execute(query, (user_id, guild_id, reason, moderator_id))
    