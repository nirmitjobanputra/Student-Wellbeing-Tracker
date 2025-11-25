import sqlite3

DB_PATH = "PAI_Group.db"   # the SQLite database file name
SCHEMA_FILE = "schema.sql" # the .sql file with all the CREATE TABLE commands

def apply_schema():
    # Read all the SQL text from schema.sql
    with open(SCHEMA_FILE, "r", encoding="utf-8") as f:
        schema_sql = f.read()

    # Connect to the SQLite database
    #    - If PAI_Group.db doesn't exist, it's created.
    conn = sqlite3.connect(DB_PATH)

    # Run the entire schema.sql contents as SQL commands
    conn.executescript(schema_sql)
    # executescript can run multiple statements separated by semicolons.

    # Save changes and close the connection
    conn.commit()
    conn.close()

    print("Schema applied successfully to", DB_PATH)

if __name__ == "__main__":
    apply_schema()