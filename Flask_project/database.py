import sqlite3


def create_database():
    # Izveido nepieciešamās tabulas un sākotnējos datus.
    conn = sqlite3.connect("./database.db")

    # Valodu tabula
    conn.execute("""
        CREATE TABLE IF NOT EXISTS languages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE)""")

    # Projektu tabula
    conn.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_name TEXT NOT NULL,
            source_language_id INTEGER,
            target_language_id INTEGER,
            custom_source TEXT,
            custom_target TEXT,
            price REAL,
            start_date TEXT,
            end_date TEXT,
            completed INTEGER DEFAULT 0,
            FOREIGN KEY (source_language_id) REFERENCES languages(id),
            FOREIGN KEY (target_language_id) REFERENCES languages(id))""")

    # Sākotnējo valodu pievienošana
    languages = ["Latviešu", "Angļu", "Vācu", "Franču", "Krievu"]

    for lang in languages:
        try:
            conn.execute("INSERT INTO languages (name) VALUES (?)", (lang,))
        except:
            pass

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_database()
