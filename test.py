from utils.config import RootConfig
from tomllib import load

raw = load(open("test.toml", "rb"))

config = RootConfig.model_validate(raw)

print(config.bot.logging.level)

