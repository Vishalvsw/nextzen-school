from app.database import engine, Base
from app.models import Admin
from sqlalchemy.orm import sessionmaker
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def init_database():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    
    Session = sessionmaker(bind=engine)
    db = Session()
    
    # Check if admin exists
    admin = db.query(Admin).filter(Admin.username == "admin").first()
    if not admin:
        print("Creating admin user...")
        admin_user = Admin(
            username="admin",
            email="admin@school.com",
            password_hash=pwd_context.hash("admin123"),
            full_name="System Administrator",
            role="admin",
            is_active=True
        )
        db.add(admin_user)
        db.commit()
        print("✅ Admin user created successfully!")
        print("   Username: admin")
        print("   Password: admin123")
    else:
        print("✅ Admin user already exists")
    
    db.close()

if __name__ == "__main__":
    init_database()
