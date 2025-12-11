import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

print("=" * 60)
print("🔍 TESTING CONFIGURATION")
print("=" * 60)

# Load .env
load_dotenv()

# Check if DATABASE_URL exists
db_url = os.getenv('DATABASE_URL')

if not db_url:
    print("❌ DATABASE_URL not found in .env file!")
    print("\nExpected .env content:")
    print("DATABASE_URL=postgresql://postgres:devi@localhost:5432/healthcare_database")
    exit(1)

# Show configuration (hide password)
parts = db_url.split('@')
if len(parts) == 2:
    user_part = parts[0].split('//')[1].split(':')[0]
    host_part = parts[1]
    print(f"✅ Database URL found")
    print(f"   Username: {user_part}")
    print(f"   Host: {host_part}")
    print(f"   Password: {'*' * 8} (hidden)")
else:
    print(f"✅ Database URL: {db_url}")

print("\n" + "-" * 60)
print("Testing connection...")
print("-" * 60)

try:
    engine = create_engine(db_url, pool_pre_ping=True)
    
    with engine.connect() as conn:
        result = conn.execute(text("SELECT current_database(), current_user"))
        row = result.fetchone()
        
        print(f"✅ Connected successfully!")
        print(f"   Database: {row[0]}")
        print(f"   User: {row[1]}")
        
        # Test tables
        result = conn.execute(text("SELECT COUNT(*) FROM patients"))
        count = result.scalar()
        print(f"✅ Found {count} patients")
        
        print("\n" + "=" * 60)
        print("🎉 CONFIGURATION IS CORRECT!")
        print("=" * 60)

except Exception as e:
    print(f"\n❌ CONNECTION FAILED!")
    print(f"Error: {e}")
    print("\n💡 Check:")
    print("1. Is PostgreSQL running?")
    print("2. Is password 'devi' correct?")
    print("3. Does database 'healthcare_database' exist?")