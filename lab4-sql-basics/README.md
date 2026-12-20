# Лабораторная работа №4: Основы SQL и работа с SQLite

**Студент:** Попова Виктория Романовна
**Группа:** ПИЖ-б-о-25-1(1)
**Вариант:** 11
**Технология:** Python + sqlite3

## Содержание
- [Цель работы](#цель-работы)
- [Теоретическое обоснование](#теоретическое-обоснование)
- [Выполнение практического примера](#выполнение-практического-примера)
- [Выполнение индивидуального задания](#выполнение-индивидуального-задания)
- [Контрольные вопросы](#контрольные-вопросы)
- [Вывод](#вывод)
- [Список использованных источников](#список-использованных-источников)

## Цель работы
Освоить базовые операции SQL. Научиться создавать таблицы, наполнять их данными, выполнять выборку, обновление и удаление записей. Понять разницу между SQL-запросами и работой с данными в памяти. Научиться использовать SQLite в качестве локальной СУБД для прототипирования и обучения.

## Теоретическое обоснование

### *1. Что такое SQL и SQLite*
**SQL** (Structured Query Language) — это декларативный язык структурированных запросов для работы с реляционными базами данных. Он позволяет создавать таблицы, манипулировать данными, управлять доступом и транзакциями.

**SQLite** — это встроенная (embedded) реляционная СУБД, которая хранит всю базу данных в одном локальном файле. Она не требует установки отдельного сервера, настройки пользователей или открытия портов. Идеально подходит для обучения и прототипирования. Синтаксис SQL в SQLite практически идентичен PostgreSQL и MySQL.

### *2. Типы данных в SQLite*
SQLite использует динамическую типизацию, но поддерживает 5 основных типов:
- `INTEGER` — целые числа;
- `REAL` — числа с плавающей точкой;
- `TEXT` — строки;
- `BLOB` — бинарные данные;
- `NULL` — отсутствие значения.

### *3. Основные группы команд SQL*
- **DDL (Data Definition Language)** — создание структуры (`CREATE TABLE`).
- **DML (Data Manipulation Language)** — работа с данными (`INSERT`, `SELECT`, `UPDATE`, `DELETE`).

Ключевые ограничения при создании таблиц:
- `PRIMARY KEY` — первичный ключ;
- `AUTOINCREMENT` — автоматическое увеличение;
- `NOT NULL` — обязательное поле;
- `DEFAULT` — значение по умолчанию.

### *4. Фильтрация, сортировка и пагинация*
- **WHERE** — фильтрация данных по условию (`=`, `>`, `<`, `LIKE`, `BETWEEN`).
- **ORDER BY** — сортировка (`ASC` по возрастанию, `DESC` по убыванию).
- **LIMIT и OFFSET** — ограничение выборки (пагинация). `LIMIT 3 OFFSET 3` вернет элементы с 4-го по 6-й.

### *5. Агрегатные функции*
Позволяют вычислять статистику по таблице: `COUNT()` (количество), `SUM()` (сумма), `AVG()` (среднее), `MIN()` (минимум), `MAX()` (максимум).

### *6. Связи, JOIN, транзакции и индексы*
- **FOREIGN KEY** — внешний ключ, связывающий таблицу с первичным ключом другой таблицы (связь один-ко-многим).
- **JOIN** — объединение таблиц: `INNER JOIN` возвращает только совпавшие строки, `LEFT JOIN` сохраняет все строки левой таблицы.
- **GROUP BY / HAVING** — группировка строк и фильтрация уже сгруппированных данных.
- **Транзакции** (`BEGIN`, `COMMIT`, `ROLLBACK`) — выполнение операций по принципу «всё или ничего».
- **Индексы** (`CREATE INDEX`) — ускоряют поиск и сортировку; план запроса смотрится через `EXPLAIN QUERY PLAN`.

## Ход выполнения лабораторной работы

### 1. Выполнение практического примера

В качестве практического примера реализован скрипт на Python для управления базой данных городов (`cities`).

**Код скрипта (`practical4.py`):**

```python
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

```

**Результат выполнения скрипта `practical4.py`:**

<p align="center"> <img src="./screenshots/pic1bd4.png" width="600"> <br> <em>Рисунок 1 - Вывод practical4.py (часть 1)</em> </p>

<p align="center"> <img src="./screenshots/pic2bd4.png" width="600"> <br> <em>Рисунок 2 - Вывод practical4.py (часть 2)</em> </p>

**Код миграции (`init_db.sql`):**

```sql
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS recipes;
DROP TABLE IF EXISTS difficulties;

CREATE TABLE difficulties (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE recipes (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    title         TEXT    NOT NULL,
    time          INTEGER NOT NULL CHECK (time > 0),
    difficulty_id INTEGER NOT NULL,
    FOREIGN KEY (difficulty_id) REFERENCES difficulties(id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE INDEX idx_recipes_title          ON recipes(title);
CREATE INDEX idx_recipes_time           ON recipes(time);
CREATE INDEX idx_recipes_difficulty_id  ON recipes(difficulty_id);
```

### 2. Выполнение индивидуального задания (Вариант 11, Продвинутый уровень)

**Код скрипта (`db_recipes.py`):**

```python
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

```
**Результат выполнения скрипта `db_recipes.py`:**

<p align="center"> <img src="./screenshots/pic3bd4.png" width="600"> <br> <em>Рисунок 2 - Вывод в консоль результатов работы с БД рецептов (часть 1)</em> </p>

<p align="center"> <img src="./screenshots/pic4bd4.png" width="600"> <br> <em>Рисунок 2 - Вывод в консоль результатов работы с БД рецептов (часть 2)</em> </p>

<p align="center"> <img src="./screenshots/pic5bd4.png" width="600"> <br> <em>Рисунок 2 - Вывод в консоль результатов работы с БД рецептов (часть 3)</em> </p>

### 3. Ответить на контрольные вопросы

### **Контрольные вопросы**

**1. Что такое SQL? Для чего он используется?**

SQL (Structured Query Language) — это декларативный язык структурированных запросов. Он используется для создания, изменения структуры и управления данными в реляционных базах данных, а также для выполнения выборки, фильтрации и агрегации данных.

**2. Что такое SQLite? Чем он отличается от PostgreSQL/MySQL?**

SQLite — это встроенная (embedded) реляционная СУБД, которая хранит всю базу данных в одном локальном файле. В отличие от PostgreSQL или MySQL, SQLite не требует установки отдельного сервера, настройки пользователей или открытия сетевых портов. Он идеален для локальной разработки, мобильных приложений и обучения.

**3. Какие основные типы данных в SQLite?**
- `INTEGER` — целые числа.
- `REAL` — числа с плавающей точкой (дробные).
- `TEXT` — текстовые строки.
- `BLOB` — бинарные данные (файлы, изображения).
- `NULL` — отсутствие значения.

**4. Как создать таблицу? Что такое PRIMARY KEY?**

Таблица создается с помощью команды `CREATE TABLE`. `PRIMARY KEY` (первичный ключ) — это ограничение, которое делает колонку уникальным идентификатором для каждой строки. Значения в этой колонке не могут повторяться и не могут быть пустыми (`NULL`).

**5. Как вставить данные? Что делает INSERT?**

Команда INSERT INTO используется для добавления новых строк (записей) в таблицу.

**6. Как выбрать все данные из таблицы?**

С помощью команды SELECT * FROM имя_таблицы;. Звездочка * означает «выбрать все колонки».

**7. Как выбрать данные с условием? Что такое WHERE?**

WHERE — это оператор фильтрации. Он позволяет выбрать только те строки, которые соответствуют заданному условию.

**8. Как обновить данные? Что делает UPDATE?**

Команда UPDATE изменяет значения в существующих строках. Обязательно нужно указывать WHERE, иначе обновятся все строки в таблице.

**9. Как удалить данные? Что делает DELETE?**

Команда DELETE FROM удаляет строки из таблицы. Если не указать WHERE, удалятся абсолютно все данные.

**10. Что такое AUTOINCREMENT?**

Это специальное ключевое слово в SQLite, которое говорит базе данных автоматически генерировать уникальное целое число для первичного ключа (обычно на 1 больше предыдущего) при каждой вставке новой строки.

**11. Как отсортировать данные? Что делает ORDER BY?**

ORDER BY сортирует результат запроса. По умолчанию используется сортировка по возрастанию (ASC), для убывания добавляется DESC.

**12. Как ограничить количество строк? Что такое LIMIT и OFFSET?**

LIMIT ограничивает максимальное количество возвращаемых строк. OFFSET пропускает указанное количество строк перед началом вывода (используется для пагинации).

**13. Как реализовать поиск по подстроке? Что такое LIKE?**

Оператор LIKE используется для поиска по шаблону. Знак % означает любое количество символов, а _ — ровно один символ.

**14. Как выбрать данные в диапазоне? Что такое BETWEEN?**

Оператор BETWEEN проверяет, находится ли значение в заданном диапазоне (включительно).

**15. Как выбрать данные из списка? Что такое IN?**

Оператор IN проверяет, совпадает ли значение с одним из элементов в указанном списке.

**16. Какие агрегатные функции вы знаете?**

Агрегатные функции вычисляют одно значение на основе набора строк:

- COUNT() — количество строк;

- SUM() — сумма значений;

- AVG() — среднее значение;

- MIN() — минимальное значение;

- MAX() — максимальное значение.

**17. Что такое GROUP BY? Для чего используется?**

GROUP BY группирует строки с одинаковыми значениями в указанной колонке в сводные строки. Чаще всего используется вместе с агрегатными функциями для подсчета статистики по каждой группе.

**18. Чем отличается WHERE от HAVING?**

WHERE фильтрует строки до группировки (до GROUP BY). HAVING фильтрует уже сгруппированные данные (после GROUP BY), применяется к результатам агрегатных функций.

**19. Как реализовать пагинацию через SQL?**

Для пагинации используются LIMIT (размер страницы) и OFFSET (сколько записей пропустить).
Формула: OFFSET = (номер_страницы - 1) * limit.

**20. Как избежать SQL-инъекций? Что такое параметризованные запросы?**

SQL-инъекция — это атака, при которой злоумышленник вставляет вредоносный SQL-код через пользовательский ввод. Чтобы избежать этого, используются параметризованные запросы (плейсхолдеры), где данные передаются отдельно от самого SQL-запроса.
В Python (sqlite3) для этого используется знак ?:
```python
cursor.execute("SELECT * FROM users WHERE name = ?", (user_name,))
```

**21. Что такое FOREIGN KEY? Зачем нужен?**

FOREIGN KEY (внешний ключ) — это колонка, которая ссылается на первичный ключ в другой таблице. Он нужен для обеспечения ссылочной целостности (например, нельзя удалить пользователя, если у него есть заказы в другой таблице).

**22. Что такое JOIN? Какие виды JOIN вы знаете?**

JOIN используется для объединения строк из двух или более таблиц на основе связывающего их столбца. Основные виды: INNER JOIN, LEFT JOIN, RIGHT JOIN, FULL JOIN.

**23. Чем отличается INNER JOIN от LEFT JOIN?**

INNER JOIN возвращает только те строки, у которых есть совпадения в обеих таблицах.

LEFT JOIN возвращает все строки из левой таблицы, и если в правой таблице нет совпадений, то вместо данных правой таблицы подставляются NULL.

**24. Что такое подзапрос? Приведите пример.**

Подзапрос — это запрос, вложенный в другой запрос (обычно внутри WHERE или FROM).
```sql
SELECT * FROM users WHERE age > (SELECT AVG(age) FROM users);
```

**25. Что такое транзакция? Что делают BEGIN, COMMIT, ROLLBACK?**

Транзакция — это последовательность операций, которая выполняется как единое целое (либо всё, либо ничего).

- BEGIN (или BEGIN TRANSACTION) — начало транзакции.

- COMMIT — фиксация изменений (сохранение в БД).

- ROLLBACK — откат транзакции (отмена всех изменений с момента BEGIN, если произошла ошибка).

**26. Что такое индекс? Зачем нужен? Как создать?**

Индекс — это структура данных (обычно B-дерево), которая ускоряет поиск и сортировку по определенной колонке, за счет дополнительного места на диске. Создается с помощью команды:
```sql
CREATE INDEX idx_users_name ON users(name);
```

**27. Как организовать миграции БД?**

Миграции — это скрипты, которые описывают изменения в структуре БД (создание/удаление таблиц, добавление колонок). Они позволяют безопасно обновлять структуру базы данных на разных серверах без потери данных. Для Python и SQL часто используются фреймворки типа Alembic (вместе с SQLAlchemy) или Django Migrations.

**28. Что такое нормализация? Какие нормальные формы вы знаете?**

Нормализация — это процесс организации данных в БД для устранения избыточности и аномалий при обновлении. Основные формы:

- 1NF: атомарные значения (нет массивов в ячейках).

- 2NF: 1NF + отсутствие частичных зависимостей (все неключевые поля зависят от всего первичного ключа).

- 3NF: 2NF + отсутствие транзитивных зависимостей (неключевые поля не зависят друг от друга).

**29. Как оптимизировать SQL-запросы?**

Использовать индексы на колонках, по которым идет поиск или сортировка (WHERE, ORDER BY, JOIN).

Избегать SELECT *, выбирать только нужные колонки.

Использовать LIMIT для ограничения выборки.

Избегать сложных подзапросов в пользу JOIN, если это быстрее.

**30. Что такое EXPLAIN? Как использовать для анализа запросов?**

EXPLAIN (или EXPLAIN QUERY PLAN в SQLite) — это команда, которая показывает, как база данных собирается выполнять запрос (какие индексы будут использованы, в каком порядке будут сканироваться таблицы). Это помогает найти узкие места.

## Вывод

В ходе выполнения лабораторной работы №4 были освоены основы языка SQL и работа с реляционной СУБД SQLite через модуль `sqlite3` в Python.

Реализованы команды DDL (`CREATE TABLE`, `PRIMARY KEY`, `AUTOINCREMENT`, `NOT NULL`, `CHECK`, `FOREIGN KEY`) и DML (`INSERT`, `SELECT`, `UPDATE`, `DELETE`). Освоены фильтрация (`WHERE`, `LIKE`, `BETWEEN`, `IN`), сортировка (`ORDER BY`), пагинация (`LIMIT`/`OFFSET`) и агрегатные функции (`COUNT`, `SUM`, `AVG`, `MIN`, `MAX`).

На продвинутом уровне создана вторая таблица `difficulties` со связью один-ко-многим через `FOREIGN KEY`, выполнены `INNER JOIN` и `LEFT JOIN`, применены `GROUP BY + HAVING` и подзапрос. Показана работа транзакций (`BEGIN/ROLLBACK/COMMIT`), созданы индексы и проанализирован план выполнения запроса через `EXPLAIN QUERY PLAN`.

Структура БД вынесена в отдельный файл миграции `init_db.sql`, а сами файлы БД добавлены в `.gitignore`.

## Список использованных источников

1. **Официальная документация SQLite** — https://www.sqlite.org/docs.html

2. **Документация Python по модулю sqlite3** — https://docs.python.org/3/library/sqlite3.html

3. **Руководство по SQL (MDN)** — https://developer.mozilla.org/ru/docs/Glossary/SQL

4. **SQL Tutorial (W3Schools)** — https://www.w3schools.com/sql/