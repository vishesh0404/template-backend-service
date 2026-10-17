import os

os.environ.setdefault("APP_ENV", "test")
os.environ.setdefault("APP_NAME", "template-backend-service")
os.environ.setdefault("LOG_LEVEL", "INFO")
os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+psycopg://template:template@127.0.0.1:9/template",
)
os.environ.setdefault("IDENTITY_PROVIDER", "unconfigured")
