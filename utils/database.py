from asqlite import Pool, create_pool
from typing import Any, Optional, List, Dict
from collections.abc import Sequence
from pathlib import Path
from utils.botlogger import logger

class DBHandler:
    """Handles database operations with error handling and logging."""
    
    pool: Optional[Pool] = None

    def __init__(self, db_path: str | Path):
        """Initialize database handler with path."""
        self.db_path = str(db_path)
        # Ensure parent directory exists
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    async def setup(self) -> None:
        """Set up database connection pool."""
        try:
            self.pool = await create_pool(self.db_path)
            logger.info(f"Connected to database at {self.db_path}")
        except Exception as e:
            logger.error(f"Failed to create database pool: {e}")
            raise

    async def create_tables(self) -> None:
        """Create required database tables if they don't exist."""
        if not self.pool:
            raise RuntimeError("Database not initialized. Call setup() first.")
            
        try:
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
            logger.info("Database tables created/verified successfully")
        except Exception as e:
            logger.error(f"Failed to create database tables: {e}")
            raise

    async def close(self) -> None:
        """Close database connection pool."""
        if self.pool:
            try:
                await self.pool.close()
                logger.info("Database connection closed")
            except Exception as e:
                logger.error(f"Error closing database connection: {e}")
                raise

    async def execute(
        self, 
        query: str, 
        params: dict[str, Any] | Sequence[Any] = []
    ) -> None:
        """Execute a database query with parameters."""
        if not self.pool:
            raise RuntimeError("Database not initialized")
            
        try:
            async with self.pool.acquire() as conn:
                await conn.execute(query, params)
                await conn.commit()
        except Exception as e:
            logger.error(f"Query execution failed: {e}\nQuery: {query}\nParams: {params}")
            raise

    async def insert_warning(
        self, 
        *, 
        user_id: int, 
        moderator_id: int, 
        guild_id: int, 
        reason: str
    ) -> None:
        """Insert a warning into the database."""
        query = """
        INSERT INTO warnings (user_id, guild_id, reason, moderator_id)
        VALUES (?, ?, ?, ?)
        """
        try:
            await self.execute(query, (user_id, guild_id, reason, moderator_id))
            logger.info(f"Warning recorded for user {user_id} in guild {guild_id}")
        except Exception as e:
            logger.error(f"Failed to insert warning: {e}")
            raise

    async def get_warnings(
        self, 
        user_id: int, 
        guild_id: int
    ) -> List[Dict[str, Any]]:
        """Get all warnings for a user in a specific guild."""
        if not self.pool:
            raise RuntimeError("Database not initialized")
            
        query = """
        SELECT * FROM warnings 
        WHERE user_id = ? AND guild_id = ?
        ORDER BY timestamp DESC
        """
        try:
            async with self.pool.acquire() as conn:
                cursor = await conn.execute(query, (user_id, guild_id))
                warnings = await cursor.fetchall()
                return [dict(warning) for warning in warnings]
        except Exception as e:
            logger.error(f"Failed to fetch warnings: {e}")
            raise
