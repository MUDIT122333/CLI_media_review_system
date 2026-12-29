import pytest
from database import connection

@pytest.fixture
def test_db(tmp_path, monkeypatch):
    monkeypatch.setattr(connection, "DB_PATH", tmp_path / "test.db")
    connection.initialize_database()
