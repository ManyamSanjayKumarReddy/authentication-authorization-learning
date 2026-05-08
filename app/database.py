from app.config import get_settings

settings = get_settings()

TORTOISE_ORM = {
    "connections": {
        "default": settings.DATABASE_URL
    },
    "apps": {
        "models": {
            "models": ["app.models.user", "aerich.models", "app.models.refresh_tokens"],
            "default_connection": "default"
        }
    }
}
