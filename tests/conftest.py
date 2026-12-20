from contextlib import closing

import pytest

from learning_agent.store import Store


@pytest.fixture(autouse=True)
def isolated(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("LEARNING_DB", str(tmp_path / "progress.sqlite3"))
    for name in ("GROQ_API_KEY", "GROQ_MODEL", "TAVILY_API_KEY"):
        monkeypatch.delenv(name, raising=False)

    def unexpected(*args, **kwargs):
        pytest.fail("Unexpected external request")

    monkeypatch.setattr("httpx.post", unexpected)


@pytest.fixture
def store(tmp_path):
    with closing(Store(tmp_path / "progress.sqlite3")) as database:
        yield database
