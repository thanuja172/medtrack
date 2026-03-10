import sqlite3

def check_database():
    """Check if database is connected and has data"""
    
    try:
        # Connect to database
        con = sqlite3.connect("database.db")
        cur = con.cursor()
        
        print("✓ Database connected successfully!")
        print()
        
        # Check tables
        cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cur.fetchall()
        
        print("Tables found:")
        for table in tables:
            print(f"  - {table[0]}")
        print()
        
        # Check data in each table
        print("Data Summary:")
        
        try:
            cur.execute("SELECT COUNT(*) FROM users")
            count = cur.fetchone()[0]
            print(f"  Users: {count}")
        except:
            print("  Users: Table not found")
        
        try:
            cur.execute("SELECT COUNT(*) FROM appointments")
            count = cur.fetchone()[0]
            print(f"  Appointments: {count}")
        except:
            print("  Appointments: Table not found")
        
        try:
            cur.execute("SELECT COUNT(*) FROM medical_records")
            count = cur.fetchone()[0]
            print(f"  Medical Records: {count}")
        except:
            print("  Medical Records: Table not found")
        
        try:
            cur.execute("SELECT COUNT(*) FROM contacts")
            count = cur.fetchone()[0]
            print(f"  Contacts: {count}")
        except:
            print("  Contacts: Table not found")
        
        print()
        print("✓ Database check completed successfully!")
        
        con.close()
        
    except sqlite3.DatabaseError as e:
        print(f"✗ Database error: {e}")
    except FileNotFoundError:
        print("✗ Database file not found. Run: python create_db.py")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")

if __name__ == "__main__":
    check_database()
