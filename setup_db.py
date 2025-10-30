"""
Database Setup Script for Booking System
Run this first to create the database and tables
"""

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

# Database configuration
DB_HOST = 'localhost'
DB_PORT = 5432
DB_USER = 'postgres'
DB_PASSWORD = 'postgres'
DB_NAME = 'booking_db'


def create_database():
    """Create the database if it doesn't exist"""
    # Connect to PostgreSQL server (default postgres database)
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database='postgres'
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()
    
    # Check if database exists
    cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (DB_NAME,))
    exists = cursor.fetchone()
    
    if not exists:
        print(f"Creating database: {DB_NAME}")
        cursor.execute(f"CREATE DATABASE {DB_NAME}")
        print(f"✅ Database '{DB_NAME}' created successfully!")
    else:
        print(f"ℹ️  Database '{DB_NAME}' already exists")
    
    cursor.close()
    conn.close()


def setup_tables():
    """Create tables and insert sample data"""
    # Connect to our new database
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME
    )
    cursor = conn.cursor()
    
    # Drop table if exists (for clean setup)
    print("Dropping existing tables...")
    cursor.execute("DROP TABLE IF EXISTS seats")
    
    # Create seats table
    print("Creating 'seats' table...")
    cursor.execute("""
        CREATE TABLE seats (
            id INTEGER PRIMARY KEY,
            isbooked INTEGER DEFAULT 0,
            name VARCHAR(100)
        )
    """)
    
    # Insert 15 sample seats
    print("Inserting sample seats (1-15)...")
    for i in range(1, 16):
        cursor.execute(
            "INSERT INTO seats (id, isbooked, name) VALUES (%s, %s, %s)",
            (i, 0, None)
        )
    
    conn.commit()
    print("✅ Tables created and sample data inserted!")
    
    # Verify
    cursor.execute("SELECT COUNT(*) FROM seats")
    count = cursor.fetchone()[0]
    print(f"✅ Total seats in database: {count}")
    
    cursor.close()
    conn.close()


def main():
    print("\n" + "="*60)
    print("🎬 BOOKING SYSTEM - DATABASE SETUP")
    print("="*60 + "\n")
    
    try:
        print("Step 1: Creating database...")
        create_database()
        
        print("\nStep 2: Setting up tables...")
        setup_tables()
        
        print("\n" + "="*60)
        print("✅ DATABASE SETUP COMPLETE!")
        print("="*60)
        print("\nYou can now run the application:")
        print("  python app.py")
        print("\nThen open your browser to:")
        print("  http://localhost:8080")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        print("\nMake sure PostgreSQL is running and credentials are correct!")
        print("You may need to update the DB_* variables in this script.\n")


if __name__ == '__main__':
    main()
