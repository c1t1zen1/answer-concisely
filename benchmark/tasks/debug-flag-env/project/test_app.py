import importlib


def _app(monkeypatch, value):
    if value is None:
        monkeypatch.delenv("APP_DEBUG", raising=False)
    else:
        monkeypatch.setenv("APP_DEBUG", value)
    import settings
    import app
    importlib.reload(settings)
    importlib.reload(app)
    return app.create_app()


def test_debug_true(monkeypatch):
    assert _app(monkeypatch, "true")["debug"]


def test_debug_false(monkeypatch):
    assert not _app(monkeypatch, "false")["debug"]
