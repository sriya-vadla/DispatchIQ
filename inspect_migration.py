import sys
sys.path.insert(0, "backend")

from sqlalchemy import inspect, text
from apps.database import engine

inspector = inspect(engine)
tables = inspector.get_table_names()

print("TOKEN TABLE EXISTS:", "company_verification_tokens" in tables)

if "company_verification_tokens" in tables:
    print("TOKEN INDEXES:", inspector.get_indexes("company_verification_tokens"))
    print("TOKEN UNIQUE CONSTRAINTS:", inspector.get_unique_constraints("company_verification_tokens"))
else:
    print("TOKEN TABLE NOT FOUND")

with engine.connect() as connection:
    result = connection.execute(
        text("SELECT role_id, role_name FROM roles WHERE role_name = 'Super Admin'")
    )
    print("SUPER ADMIN ROLE:", result.fetchall())
