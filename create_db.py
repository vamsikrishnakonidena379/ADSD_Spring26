import sqlite3
try:
    with sqlite3.connect("pets.db") as conn:
        print("Database pets.db  created")
except sqlite3.OperationalError as e:
    print("unable to create the pets.db database")
