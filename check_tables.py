import sqlite3

DB_PATH = "pai_group.db"

# check which tables are in database
def show_tables():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Ask SQLite what tables exist
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
    tables = cur.fetchall()

    print("Tables in database:")
    for (name,) in tables:
        print(f" - {name}")

    conn.close()

if __name__ == "__main__":
    show_tables()
