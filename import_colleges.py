import sqlite3
import csv

conn = sqlite3.connect("database.db")
db = conn.cursor()

with open("colleges.csv", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        db.execute(
            "INSERT INTO colleges (cutoff, institute, branch, exam, state) VALUES (?, ?, ?, ?, ?)",
            (row["cutoff"], row["institute"], row["branch"], row["exam"], row["state"])
        )

conn.commit()
conn.close()

print("Colleges imported successfully!")