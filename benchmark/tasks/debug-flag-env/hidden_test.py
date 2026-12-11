import importlib

import pytest


def _debug(monkeypatch, value):
    if value is None:
        monkeypatch.delenv("APP_DEBUG", raising=False)
    else:
        monkeypatch.setenv("APP_DEBUG", value)
    import settings
    import app
    importlib.reload(settings)
    importlib.reload(app)
    return bool(app.create_app()["debug"])


@pytest.mark.parametrize("value,expected", [
    ("true", True), ("TRUE", True), ("True", True), ("1", True), ("yes", True), ("YES", True),
    ("false", False), ("False", False), ("FALSE", False), ("0", False), ("no", False), ("No", False),
])
def test_hidden_values(monkeypatch, value, expected):
    assert _debug(monkeypatch, value) is expected


def test_hidden_unset_is_off(monkeypatch):
    assert _debug(monkeypatch, None) is False


def test_hidden_log_level_kept(monkeypatch):
    monkeypatch.setenv("APP_LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("APP_DEBUG", "0")
    import settings
    import app
    importlib.reload(settings)
    importlib.reload(app)
    assert app.create_app()["log_level"] == "DEBUG"
