import sqlite3

DB_PATH = "PAI_Group.db"

TABLES = [
    "Role",
    "Student",
    "[User]",              # quoted because it's a reserved-ish word
    "Course",
    "StudentCourse",
    "Survey",
    "Attendance",
    "Assignment",
    "AssignmentSubmission",
]

def preview_table(table_name, n=5):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    print(f"\n=== {table_name} (up to {n} rows) ===")
    try:
        cur.execute(f"SELECT * FROM {table_name} LIMIT {n};")
        rows = cur.fetchall()
        for row in rows:
            print(row)
        if not rows:
            print("  (no rows)")
    except Exception as e:
        print(f"  Error reading {table_name}: {e}")

    conn.close()


if __name__ == "__main__":
    for t in TABLES:
        preview_table(t, n=5)
