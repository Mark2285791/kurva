import sqlite3

con = sqlite3.connect("sklad.db")
c = con.cursor()


def create():
    c.execute("""CREATE TABLE IF NOT EXISTS readings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        temp REAL,
        hum INTEGER,
        time TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS violations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        reading_id INTEGER REFERENCES readings(id),
        reason TEXT,
        duration INTEGER,
        time TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS cooling (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        state TEXT,
        mode TEXT,
        time TEXT)""")
    con.commit()


def clear():
    c.execute("DELETE FROM violations")
    c.execute("DELETE FROM cooling")
    c.execute("DELETE FROM readings")
    c.execute("DELETE FROM sqlite_sequence")
    con.commit()


def add_reading(temp, hum, time):
    c.execute("INSERT INTO readings (temp, hum, time) VALUES (?, ?, ?)", (temp, hum, time))
    con.commit()
    return c.lastrowid


def add_violation(reading_id, reason, duration, time):
    c.execute("INSERT INTO violations (reading_id, reason, duration, time) VALUES (?, ?, ?, ?)",
              (reading_id, reason, duration, time))
    con.commit()


def add_cooling(state, mode, time):
    c.execute("INSERT INTO cooling (state, mode, time) VALUES (?, ?, ?)", (state, mode, time))
    con.commit()


def count_violations():
    return c.execute("SELECT COUNT(*) FROM violations").fetchone()[0]


def violations_time():
    return c.execute("SELECT SUM(duration) FROM violations").fetchone()[0] or 0


def last_violations():
    return c.execute("""SELECT violations.time, violations.reason, violations.duration, readings.temp, readings.hum
                        FROM violations
                        JOIN readings ON violations.reading_id = readings.id
                        ORDER BY violations.id DESC LIMIT 10""").fetchall()
