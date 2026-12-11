import settings


def create_app():
    config = {"debug": False, "log_level": settings.LOG_LEVEL}
    if settings.DEBUG:
        config["debug"] = True
    return config
