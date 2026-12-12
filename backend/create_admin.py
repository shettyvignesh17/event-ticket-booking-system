"""Usage: python create_admin.py admin@example.com yourpassword"""
import sys
from sqlalchemy import select
from app.database import Base, SessionLocal, engine
from app.models import User
from app.schemas import Credentials
from app.security import hash_password

creds = Credentials(email=sys.argv[1], password=sys.argv[2])
Base.metadata.create_all(engine)
with SessionLocal() as db:
    email = creds.email.lower()
    user = db.scalar(select(User).where(User.email == email)) or User(email=email)
    user.password_hash, user.is_admin = hash_password(creds.password), True
    db.add(user)
    db.commit()
print("Admin ready:", email)
