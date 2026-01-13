import json
from logging.config import dictConfig

from app.core.config_stores.env_settings import EnvSettings

print("---------  Start Configuration Loading  ---------------------------")

print("Using Env Settings")
settings = EnvSettings()

print("---------  End Configuration Loading  -----------------------------")

# setup loggers
with open(
    f"{settings.BASE_DIR}/etc/logging.json", encoding="utf-8"
) as logging_conf_dict:
    dictConfig(json.loads(logging_conf_dict.read()))
