# Creates (or resets) the sample student.db database used by app.py.
import sqlite3

STUDENTS = [
    ("Mubasheer", "Gen AI", "A", 68),
    ("Muhammd", "Agentic AI", "A", 76),
    ("Ahmed", "Power bi", "A", 90),
    ("Mustafa", "web dev", "A", 75),
    ("Matt", "Gen AI", "A", 43),
]

connection = sqlite3.connect("student.db")
cursor = connection.cursor()

cursor.execute("DROP TABLE IF EXISTS STUDENT")
cursor.execute(
    "CREATE TABLE STUDENT(NAME VARCHAR(25), CLASS VARCHAR(25), SECTION VARCHAR(25), MARKS INT)"
)
cursor.executemany("INSERT INTO STUDENT VALUES (?, ?, ?, ?)", STUDENTS)
connection.commit()

print("The inserted records are:")
for row in cursor.execute("SELECT * FROM STUDENT"):
    print(row)

connection.close()
