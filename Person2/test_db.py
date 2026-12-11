import sqlite3

connection = sqlite3.connect("insurance.db")
cursor = connection.cursor()

cursor.execute("SELECT * FROM insurance")
rows = cursor.fetchall()

print("Insurance Records:")
print("------------------")

for row in rows:
    print(row)

connection.close()
