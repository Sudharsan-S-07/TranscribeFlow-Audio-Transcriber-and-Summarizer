import sqlite3

conn = sqlite3.connect("users.db")
cursor = conn.cursor()
cursor.execute("""CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT,username TEXT UNIQUE NOT NULL,password TEXT NOT NULL)""")
cursor.execute("""CREATE TABLE IF NOT EXISTS audio_files (id INTEGER PRIMARY KEY AUTOINCREMENT,filename TEXT NOT NULL,filepath TEXT NOT NULL,uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
cursor.execute("""INSERT OR IGNORE INTO users (username, password)VALUES ('transcribe', '1234')""")
conn.commit()
conn.close()
