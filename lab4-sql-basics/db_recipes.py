import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("lab4_recipes.db")
INIT_SQL = Path(__file__).with_name("init_db.sql")


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.isolation_level = None          # ручное управление транзакциями
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def show(title, rows):
    print(f"\n{title}")
    for row in rows:
        print(dict(row))


def main():
    conn = connect()

    # 1. Миграция: выполняем init_db.sql
    conn.executescript(INIT_SQL.read_text(encoding="utf-8"))
    print("Миграция выполнена: таблицы difficulties, recipes, индексы созданы")

    # 2. INSERT — сложности
    difficulties = [
        ("Легко",),
        ("Средне",),
        ("Сложно",),
        ("Очень сложно",),  # специально без рецептов — для LEFT JOIN
    ]
    conn.executemany("INSERT INTO difficulties(name) VALUES (?)", difficulties)

    diff_id = {
        row["name"]: row["id"]
        for row in conn.execute("SELECT id, name FROM difficulties")
    }

    # 3. INSERT — рецепты
    recipes = [
        ("Борщ",      60, diff_id["Средне"]),
        ("Сырники",   20, diff_id["Легко"]),
        ("Хинкали",   90, diff_id["Сложно"]),
        ("Окрошка",   15, diff_id["Легко"]),
        ("Пельмени",  50, diff_id["Средне"]),
        ("Плов",      45, diff_id["Средне"]),
    ]
    conn.executemany(
        "INSERT INTO recipes(title, time, difficulty_id) VALUES (?, ?, ?)",
        recipes,
    )
    print("INSERT: 4 сложности, 6 рецептов")

    show("SELECT * FROM recipes", conn.execute("SELECT * FROM recipes"))

    show(
        "WHERE time > 30",
        conn.execute("SELECT * FROM recipes WHERE time > ?", (30,)),
    )

    conn.execute("UPDATE recipes SET time = ? WHERE id = ?", (70, 1))
    show("После UPDATE id=1 (Борщ → 70 мин)",
         conn.execute("SELECT * FROM recipes WHERE id = 1"))

    conn.execute("DELETE FROM recipes WHERE id = ?", (6,))
    show("После DELETE id=6 (Плов)",
         conn.execute("SELECT * FROM recipes"))

    show("ORDER BY time ASC",
         conn.execute("SELECT * FROM recipes ORDER BY time ASC"))

    show("ORDER BY time DESC",
         conn.execute("SELECT * FROM recipes ORDER BY time DESC"))

    show("LIMIT 2 OFFSET 0 — страница 1",
         conn.execute("SELECT * FROM recipes ORDER BY id LIMIT 2 OFFSET 0"))

    show("LIMIT 2 OFFSET 2 — страница 2",
         conn.execute("SELECT * FROM recipes ORDER BY id LIMIT 2 OFFSET 2"))

    show("LIKE '%ники%'",
         conn.execute(
             "SELECT * FROM recipes WHERE title LIKE ?", ("%ники%",)
         ))

    show("BETWEEN 20 AND 60",
         conn.execute(
             "SELECT * FROM recipes WHERE time BETWEEN ? AND ?", (20, 60)
         ))

    show("IN ('Легко', 'Средне')",
         conn.execute("""
             SELECT r.id, r.title, r.time, d.name AS difficulty
             FROM recipes r
             JOIN difficulties d ON d.id = r.difficulty_id
             WHERE d.name IN (?, ?)
             ORDER BY r.id
         """, ("Легко", "Средне")))

    show("Агрегаты",
         conn.execute("""
             SELECT COUNT(*) AS total,
                    SUM(time) AS sum_time,
                    AVG(time) AS avg_time,
                    MIN(time) AS min_time,
                    MAX(time) AS max_time
             FROM recipes
         """))

    show("GROUP BY difficulty",
         conn.execute("""
             SELECT d.name AS difficulty,
                    COUNT(r.id) AS cnt,
                    AVG(r.time) AS avg_time
             FROM difficulties d
             LEFT JOIN recipes r ON r.difficulty_id = d.id
             GROUP BY d.id, d.name
             ORDER BY d.name
         """))

    show("INNER JOIN recipes + difficulties",
         conn.execute("""
             SELECT r.id, r.title, r.time, d.name AS difficulty
             FROM recipes r
             INNER JOIN difficulties d ON d.id = r.difficulty_id
             ORDER BY r.id
         """))

    show("LEFT JOIN: все сложности, даже без рецептов",
         conn.execute("""
             SELECT d.name AS difficulty, r.title
             FROM difficulties d
             LEFT JOIN recipes r ON r.difficulty_id = d.id
             ORDER BY d.id, r.id
         """))

    show("GROUP BY + HAVING: среднее время > 30",
         conn.execute("""
             SELECT d.name AS difficulty,
                    COUNT(r.id) AS cnt,
                    AVG(r.time) AS avg_time
             FROM recipes r
             JOIN difficulties d ON d.id = r.difficulty_id
             GROUP BY d.id, d.name
             HAVING AVG(r.time) > 30
         """))

    show("Подзапрос: рецепты дольше среднего времени",
         conn.execute("""
             SELECT * FROM recipes
             WHERE time > (SELECT AVG(time) FROM recipes)
             ORDER BY time DESC
         """))

    print("\nТранзакция ROLLBACK")
    conn.execute("BEGIN")
    conn.execute(
        "INSERT INTO recipes(title, time, difficulty_id) VALUES (?, ?, ?)",
        ("Временный рецепт", 999, diff_id["Легко"]),
    )
    print("Количество внутри транзакции:",
          conn.execute("SELECT COUNT(*) FROM recipes").fetchone()[0])
    conn.execute("ROLLBACK")
    print("Количество после ROLLBACK:",
          conn.execute("SELECT COUNT(*) FROM recipes").fetchone()[0])

    print("\nТранзакция COMMIT")
    conn.execute("BEGIN")
    conn.execute("UPDATE recipes SET time = time + 1 WHERE id = ?", (2,))
    conn.execute("COMMIT")
    show("После COMMIT update id=2",
         conn.execute("SELECT * FROM recipes WHERE id = 2"))

    print("\nEXPLAIN QUERY PLAN (используется индекс idx_recipes_time)")
    for row in conn.execute(
        "EXPLAIN QUERY PLAN SELECT * FROM recipes WHERE time > ?", (30,)
    ):
        print(dict(row))

    conn.close()


if __name__ == "__main__":
    main()
