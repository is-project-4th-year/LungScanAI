"""
Script to create an admin user or promote an existing user to admin
Usage:
    python create_admin.py --username admin --email admin@hospital.com --password secret123
    python create_admin.py --username existing_user --promote
"""

import sys
import argparse
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.core.database import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash


def create_admin_user(username: str, email: str, password: str, first_name: str = "Admin", last_name: str = "User"):
    """Create a new admin user"""
    db = SessionLocal()
    try:
        # Check if user already exists
        existing_user = db.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()
        
        if existing_user:
            print(f"❌ User with username '{username}' or email '{email}' already exists!")
            print(f"   To promote this user to admin, use: python create_admin.py --username {username} --promote")
            return False
        
        # Create new admin user
        hashed_password = get_password_hash(password)
        admin_user = User(
            username=username,
            email=email,
            hashed_password=hashed_password,
            first_name=first_name,
            last_name=last_name,
            is_active=True,
            is_admin=True
        )
        
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        print(f"✅ Admin user created successfully!")
        print(f"   Username: {username}")
        print(f"   Email: {email}")
        print(f"   Name: {first_name} {last_name}")
        print(f"   Admin: Yes")
        return True
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error creating admin user: {e}")
        return False
    finally:
        db.close()


def promote_to_admin(username: str):
    """Promote an existing user to admin"""
    db = SessionLocal()
    try:
        # Find user by username or email
        user = db.query(User).filter(
            (User.username == username) | (User.email == username)
        ).first()
        
        if not user:
            print(f"❌ User '{username}' not found!")
            print(f"   Please check the username or email and try again.")
            return False
        
        if user.is_admin:
            print(f"ℹ️  User '{username}' is already an admin!")
            return True
        
        # Promote to admin
        user.is_admin = True
        db.commit()
        
        print(f"✅ User promoted to admin successfully!")
        print(f"   Username: {user.username}")
        print(f"   Email: {user.email}")
        print(f"   Name: {user.first_name} {user.last_name}")
        print(f"   Admin: Yes (updated)")
        return True
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error promoting user: {e}")
        return False
    finally:
        db.close()


def list_users():
    """List all users with their admin status"""
    db = SessionLocal()
    try:
        users = db.query(User).all()
        
        if not users:
            print("No users found in the database.")
            return
        
        print(f"\n{'Username':<20} {'Email':<30} {'Name':<25} {'Admin':<8} {'Active':<8}")
        print("-" * 95)
        for user in users:
            admin_status = "✓ Yes" if user.is_admin else "✗ No"
            active_status = "✓ Yes" if user.is_active else "✗ No"
            name = f"{user.first_name} {user.last_name}"
            print(f"{user.username:<20} {user.email:<30} {name:<25} {admin_status:<8} {active_status:<8}")
        print()
        
    except Exception as e:
        print(f"❌ Error listing users: {e}")
    finally:
        db.close()


def main():
    parser = argparse.ArgumentParser(
        description="Create an admin user or promote an existing user to admin",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create a new admin user
  python create_admin.py --username admin --email admin@hospital.com --password secret123
  
  # Create admin with full name
  python create_admin.py --username admin --email admin@hospital.com --password secret123 --first-name "John" --last-name "Doe"
  
  # Promote existing user to admin
  python create_admin.py --username existing_user --promote
  
  # List all users
  python create_admin.py --list
        """
    )
    
    parser.add_argument('--username', '-u', type=str, help='Username for the admin user')
    parser.add_argument('--email', '-e', type=str, help='Email for the admin user')
    parser.add_argument('--password', '-p', type=str, help='Password for the admin user')
    parser.add_argument('--first-name', '-f', type=str, default='Admin', help='First name (default: Admin)')
    parser.add_argument('--last-name', '-l', type=str, default='User', help='Last name (default: User)')
    parser.add_argument('--promote', action='store_true', help='Promote an existing user to admin')
    parser.add_argument('--list', action='store_true', help='List all users and their admin status')
    
    args = parser.parse_args()
    
    if args.list:
        list_users()
        return
    
    if args.promote:
        if not args.username:
            print("❌ Error: --username is required when using --promote")
            parser.print_help()
            return
        promote_to_admin(args.username)
        return
    
    if not args.username or not args.email or not args.password:
        print("❌ Error: --username, --email, and --password are required to create a new admin user")
        parser.print_help()
        return
    
    create_admin_user(
        username=args.username,
        email=args.email,
        password=args.password,
        first_name=args.first_name,
        last_name=args.last_name
    )


if __name__ == "__main__":
    main()

