import sqlite3
from pathlib import Path

DB = Path(__file__).with_name("lab4_cities.db")


def show(title, rows):
    print(f"\n {title}")
    for row in rows:
        print(row)


def main():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    # 1. DDL — пересоздание таблицы с чистым счётчиком ID
    cursor.execute("DROP TABLE IF EXISTS cities")
    cursor.execute("""
        CREATE TABLE cities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            population INTEGER,
            country TEXT DEFAULT 'Россия',
            area REAL
        )
    """)

    # 2. INSERT — 6 записей
    cities_data = [
        ("Москва", 13000000, "Россия", 2561),
        ("Санкт-Петербург", 5600000, "Россия", 1439),
        ("Новосибирск", 1600000, "Россия", 505),
        ("Екатеринбург", 1500000, "Россия", 1112),
        ("Казань", 1250000, "Россия", 425),
        ("Алматы", 2000000, "Казахстан", 682),
    ]
    cursor.executemany(
        "INSERT INTO cities (name, population, country, area) VALUES (?, ?, ?, ?)",
        cities_data,
    )

    # 3. SELECT * — все города
    cursor.execute("SELECT * FROM cities")
    show("SELECT * — все города", cursor.fetchall())

    # 4. SELECT + WHERE — население > 1.5 млн
    cursor.execute("SELECT * FROM cities WHERE population > ?", (1_500_000,))
    show("WHERE population > 1.5 млн", cursor.fetchall())

    # 5. ORDER BY — сортировка по населению (убывание)
    cursor.execute("SELECT * FROM cities ORDER BY population DESC")
    show("ORDER BY population DESC", cursor.fetchall())

    # 6. LIMIT / OFFSET — пагинация, 2 страницы по 2 записи
    cursor.execute("SELECT * FROM cities ORDER BY id LIMIT 2 OFFSET 0")
    show("LIMIT 2 OFFSET 0 — страница 1", cursor.fetchall())
    cursor.execute("SELECT * FROM cities ORDER BY id LIMIT 2 OFFSET 2")
    show("LIMIT 2 OFFSET 2 — страница 2", cursor.fetchall())

    # 7. LIKE — поиск по подстроке
    cursor.execute("SELECT * FROM cities WHERE name LIKE ?", ("%бург%",))
    show("LIKE '%бург%'", cursor.fetchall())

    # 8. BETWEEN — население в диапазоне
    cursor.execute(
        "SELECT * FROM cities WHERE population BETWEEN ? AND ?",
        (1_500_000, 6_000_000),
    )
    show("BETWEEN 1.5 млн и 6 млн", cursor.fetchall())

    # 9. IN — страны из списка
    cursor.execute(
        "SELECT * FROM cities WHERE country IN (?, ?)",
        ("Россия", "Казахстан"),
    )
    show("IN ('Россия', 'Казахстан')", cursor.fetchall())

    # 10. Агрегаты
    cursor.execute("""
        SELECT COUNT(*), SUM(population), AVG(population),
               MIN(population), MAX(population)
        FROM cities
    """)
    row = cursor.fetchone()
    print("\n Агрегаты")
    print(
        f"COUNT={row[0]}, SUM={row[1]}, AVG={row[2]:.0f}, "
        f"MIN={row[3]}, MAX={row[4]}"
    )

    # 11. GROUP BY — количество городов по странам
    cursor.execute("""
        SELECT country, COUNT(*) AS cnt
        FROM cities
        GROUP BY country
    """)
    show("GROUP BY country", cursor.fetchall())

    # 12. UPDATE — обновление одной записи
    cursor.execute("UPDATE cities SET population = ? WHERE id = ?", (13_500_000, 1))
    cursor.execute("SELECT * FROM cities WHERE id = 1")
    show("После UPDATE id=1", cursor.fetchall())

    # 13. DELETE — удаление одной записи
    cursor.execute("DELETE FROM cities WHERE id = ?", (6,))
    cursor.execute("SELECT * FROM cities")
    show("После DELETE id=6", cursor.fetchall())

    conn.commit()
    conn.close()


if __name__ == "__main__":
    main()
