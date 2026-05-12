from sqlalchemy import text
from db.session import engine

with engine.connect() as conn:
    result = conn.execute(text("SELECT 1"))
    print(result.fetchone())