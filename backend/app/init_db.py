import sys
import os
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

from app.database import init_db, SessionLocal
from app.models.user import User, UserRole
from app.crud.user import UserCRUD
from app.utils.security import hash_password
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_admin_user(
    email: str = "admin@petadoption.com",
    username: str = "admin",
    password: str = "AdminPassword123",
    full_name: str = "System Administrator"
):
    
    db = SessionLocal()
    try:
        # Check if admin already exists
        existing = UserCRUD.get_user_by_email(db, email)
        if existing:
            logger.warning(f" Admin user '{email}' already exists")
            return existing
        
        # Create admin user
        admin_user = User(
            email=email,
            username=username,
            hashed_password=hash_password(password),
            full_name=full_name,
            role=UserRole.ADMIN,
            is_active=True,
            is_verified=True,
        )
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        logger.info(f"✓ Admin user created successfully")
        logger.info(f"  Email: {email}")
        logger.info(f"  Username: {username}")
        logger.info(" Please change the default password in production")
        
        return admin_user
    except Exception as e:
        logger.error(f"Error creating admin user: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()

def create_default_roles():

    roles = [role.value for role in UserRole]
    logger.info(f"✓ Available user roles: {', '.join(roles)}")
    return roles

def initialize_database():
    
    try:
        logger.info("=" * 50)
        logger.info("Database Initialization")
        logger.info("=" * 50)
        
        # Create tables
        logger.info("\n Creating database tables...")
        init_db()
        
        # Create roles
        logger.info("\n👥 Initializing user roles...")
        create_default_roles()
        
        # Create admin user
        logger.info("\n👤 Creating admin user...")
        create_admin_user()
        
        logger.info("\n" + "=" * 50)
        logger.info(" Database initialization complete!")
        logger.info("=" * 50)
        
    except Exception as e:
        logger.error("\n Database initialization failed!")
        logger.error(str(e))
        sys.exit(1)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Database initialization")
    parser.add_argument(
        "--email",
        default="admin@petadoption.com",
        help="Admin email (default: admin@petadoption.com)"
    )
    parser.add_argument(
        "--username",
        default="admin",
        help="Admin username (default: admin)"
    )
    parser.add_argument(
        "--password",
        default="AdminPassword123",
        help="Admin password (default: AdminPassword123)"
    )
    parser.add_argument(
        "--full-name",
        default="System Administrator",
        help="Admin full name"
    )
    
    args = parser.parse_args()
    
    initialize_database()
    create_admin_user(
        email=args.email,
        username=args.username,
        password=args.password,
        full_name=args.full_name
    )
