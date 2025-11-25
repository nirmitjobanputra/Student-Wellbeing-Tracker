import pytest
import sys
import os
import sqlite3

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db_connection import get_connection

def test_db_connection():
    connection=get_connection()
    cur=connection.cursor()
    cur.execute("SELECT name FROM Role WHERE name='Admin'") # Select one row from db and test whether can be read or not.
    row=cur.fetchone()
    assert row is not None

    row_dict=dict(row)  # verify that whether the selected row can be transfered into dict 
    assert isinstance(row_dict, dict)


    