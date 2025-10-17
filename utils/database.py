from asqlite import Pool, create_pool
from typing import Any, Sequence

class DBHandler:
    pool: Pool

    def __init__(self, db_path: str):
        self.db_path = db_path

    async def setup(self):
        self.pool = await create_pool(self.db_path)
        
    async def create_tables(self):
        async with self.pool.acquire() as conn:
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
    
    async def close(self):
        await self.pool.close()

    async def execute(self, query: str, params: dict[str, Any] | Sequence[Any] = []):
        async with self.pool.acquire() as conn:
            await conn.execute(query, params)
    
    async def insert_warning(self, *, user_id: int, moderator_id: int, guild_id: int, reason: str):
        query = """
        INSERT INTO warnings (user_id, guild_id, reason, moderator_id)
        VALUES (?, ?, ?, ?)
        """
        await self.execute(query, (user_id, guild_id, reason, moderator_id))
    