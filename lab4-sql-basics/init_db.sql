PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS recipes;
DROP TABLE IF EXISTS difficulties;

-- Вторая таблица (справочник сложностей)
CREATE TABLE difficulties (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

-- Основная таблица (рецепты)
CREATE TABLE recipes (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    title         TEXT    NOT NULL,
    time          INTEGER NOT NULL CHECK (time > 0),
    difficulty_id INTEGER NOT NULL,
    FOREIGN KEY (difficulty_id) REFERENCES difficulties(id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- Индексы для ускорения поиска/сортировки
CREATE INDEX idx_recipes_title          ON recipes(title);
CREATE INDEX idx_recipes_time           ON recipes(time);
CREATE INDEX idx_recipes_difficulty_id  ON recipes(difficulty_id);
