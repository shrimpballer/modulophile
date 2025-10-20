import sys
import asyncio
from tomllib import load
from bot import Modulophile
from utils.config import RootConfig
from utils.botlogger import BotLogger, logger
from utils.database import DBHandler

async def setup_and_run():
    """Setup the bot and its dependencies."""
    # Load and validate TOML config
    try:
        logger.info("Loading configuration from test.toml")
        config = RootConfig.model_validate(load(open("test.toml", "rb")))
    except Exception as e:
        print(f"Failed to load test.toml: {e}", file=sys.stderr)
        sys.exit(1)

    # Initialize logging from config
    BotLogger.from_config(config.model_dump())

    # Initialize database
    db = DBHandler("data/bot.db")
    try:
        await db.setup()
        await db.create_tables()
    except Exception as e:
        print(f"Failed to initialize database: {e}", file=sys.stderr)
        sys.exit(1)

    # Create bot instance
    bot = Modulophile(
        owner_id=1370138886310858803,
        intents=config.bot.intents,
        prefixes=config.bot.prefixes,
        allow_mention_prefix=config.bot.allow_mention_prefix,
        db=db
    )

    try:
        await bot.start(config.bot.token)
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    except Exception as e:
        logger.error(f"Bot crashed: {e}")
    finally:
        await db.close()
        await bot.close()

def main():
    """Entry point for the bot."""
    try:
        asyncio.run(setup_and_run())
    except KeyboardInterrupt:
        print("\nBot shutdown by user")
    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()