"""
QUICK FIX: Create main_userprofile table
Save this as fix_database.py in C:\Votings1\votings1\
Then run: python fix_database.py
"""

import sqlite3
import os

def fix_database():
    db_path = 'db.sqlite3'
    
    if not os.path.exists(db_path):
        print(f"❌ Database not found: {db_path}")
        print("Make sure you're running this from the project directory!")
        return False
    
    print(f"Opening database: {db_path}")
    db = sqlite3.connect(db_path)
    cursor = db.cursor()
    
    try:
        # Check if table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='main_userprofile'")
        if cursor.fetchone():
            print("✅ Table 'main_userprofile' already exists!")
            cursor.execute("SELECT COUNT(*) FROM main_userprofile")
            count = cursor.fetchone()[0]
            print(f"   It has {count} records")
            return True
        
        print("\n📝 Creating main_userprofile table...")
        
        # Create the table
        cursor.execute("""
            CREATE TABLE main_userprofile (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                phone VARCHAR(32) NOT NULL DEFAULT '',
                avatar VARCHAR(100) NULL,
                user_id INTEGER NOT NULL UNIQUE,
                FOREIGN KEY (user_id) REFERENCES auth_user(id) ON DELETE CASCADE
            )
        """)
        
        # Create index
        cursor.execute("CREATE INDEX main_userprofile_user_id_idx ON main_userprofile(user_id)")
        
        db.commit()
        print("✅ Table created!")
        
        # Create profiles for existing users
        cursor.execute("SELECT id, username FROM auth_user")
        users = cursor.fetchall()
        
        if users:
            print(f"\n📝 Creating profiles for {len(users)} existing users...")
            for user_id, username in users:
                try:
                    cursor.execute("""
                        INSERT INTO main_userprofile (user_id, phone, avatar)
                        VALUES (?, '', NULL)
                    """, (user_id,))
                    print(f"   ✓ Created profile for user: {username}")
                except sqlite3.IntegrityError:
                    print(f"   - Profile already exists for: {username}")
            
            db.commit()
            print(f"✅ Done!")
        
        # Verify
        cursor.execute("SELECT COUNT(*) FROM main_userprofile")
        count = cursor.fetchone()[0]
        print(f"\n✅ SUCCESS! Table has {count} records")
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        db.rollback()
        return False
    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 60)
    print("FIXING: main_userprofile table")
    print("=" * 60)
    print()
    
    if fix_database():
        print("\n" + "=" * 60)
        print("✅ SUCCESS!")
        print("You can now start your server: python manage.py runserver")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("❌ FAILED!")
        print("Try running: python manage.py migrate main")
        print("=" * 60)
