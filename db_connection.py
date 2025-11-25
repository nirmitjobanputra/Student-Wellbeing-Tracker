import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(BASE_DIR, "pai_group.db")

def get_connection():
    connection=sqlite3.connect(db_path)
    connection.row_factory=sqlite3.Row #the selected row could be in dict as it is been asked
    return connection