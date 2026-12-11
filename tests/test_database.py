from sqlalchemy import text

from app.database import get_db


def test_get_db_yields_working_session_and_closes_it():
    gen = get_db()
    db = next(gen)
    assert db.execute(text("SELECT 1")).scalar() == 1
    gen.close()  # runs the finally block
