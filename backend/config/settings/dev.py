from .base import *  # noqa: F401, F403

DEBUG = True
ALLOWED_HOSTS = ["*"]

# In local dev without running PostgreSQL, allow SQLite fallback if POSTGRES_HOST isn't forced or USE_SQLITE is unset
if "USE_SQLITE" not in os.environ and not os.environ.get("DATABASE_URL"):  # noqa: F405
    # Keep PostgreSQL if explicitly configured via POSTGRES_DB, else allow SQLite in dev only when USE_SQLITE=True
    pass

CORS_ALLOW_ALL_ORIGINS = DEBUG
