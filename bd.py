import sqlite3

con = sqlite3.connect("sklad.db")
c = con.cursor()


def create():
    # показания датчика DHT11: температура, влажность и время
    c.execute("""CREATE TABLE IF NOT EXISTS readings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        temp REAL,
        hum INTEGER,
        time TEXT)""")
    # нарушения хранения: с какого показания началось, что нарушено и сколько секунд длилось
    c.execute("""CREATE TABLE IF NOT EXISTS violations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        reading_id INTEGER REFERENCES readings(id),
        reason TEXT,
        duration INTEGER,
        time TEXT)""")
    # когда включали и выключали охлаждение и в каком режиме
    c.execute("""CREATE TABLE IF NOT EXISTS cooling (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        state TEXT,
        mode TEXT,
        time TEXT)""")
    con.commit()


def clear():
    # удаляем все записи и сбрасываем счетчик id
    c.execute("DELETE FROM violations")
    c.execute("DELETE FROM cooling")
    c.execute("DELETE FROM readings")
    c.execute("DELETE FROM sqlite_sequence")
    con.commit()


def add_reading(temp, hum, time):
    # новое показание, возвращаем его id
    c.execute("INSERT INTO readings (temp, hum, time) VALUES (?, ?, ?)", (temp, hum, time))
    con.commit()
    return c.lastrowid


def add_violation(reading_id, reason, duration, time):
    # записываем нарушение когда оно закончилось
    c.execute("INSERT INTO violations (reading_id, reason, duration, time) VALUES (?, ?, ?, ?)",
              (reading_id, reason, duration, time))
    con.commit()


def add_cooling(state, mode, time):
    # охлаждение вкл/выкл
    c.execute("INSERT INTO cooling (state, mode, time) VALUES (?, ?, ?)", (state, mode, time))
    con.commit()


def count_violations():
    # сколько всего было нарушений
    return c.execute("SELECT COUNT(*) FROM violations").fetchone()[0]


def violations_time():
    # общая длительность всех нарушений в секундах
    return c.execute("SELECT SUM(duration) FROM violations").fetchone()[0] or 0


def last_violations():
    # последние 10 нарушений вместе с температурой и влажностью на момент начала
    return c.execute("""SELECT violations.time, violations.reason, violations.duration, readings.temp, readings.hum
                        FROM violations
                        JOIN readings ON violations.reading_id = readings.id
                        ORDER BY violations.id DESC LIMIT 10""").fetchall()
