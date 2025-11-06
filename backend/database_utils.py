import sqlite3
import pandas as pd
from pathlib import Path

def load_dataset_to_sqlite():
    # Шлях до CSV-файлу
    csv_path = Path("data/flowers.csv")
    db_path = Path("flowers.db")

    # Завантаження даних у DataFrame
    df = pd.read_csv(csv_path)

    # Підключення до SQLite
    conn = sqlite3.connect(db_path)
    df.to_sql("flowers", conn, if_exists="replace", index=False)
    conn.close()

def execute_query(query: str) -> list:
    """Виконує SQL-запит і повертає результат."""
    conn = sqlite3.connect("flowers.db")
    cursor = conn.cursor()
    cursor.execute(query)
    result = cursor.fetchall()
    conn.close()
    return result

# Приклад запитів для аналізу даних
QUERIES = {
    "top_10": "SELECT * FROM flowers LIMIT 10",
    "unique_species": "SELECT DISTINCT species FROM flowers",
    "filter_red_flowers": "SELECT * FROM flowers WHERE color = 'red'",
    "count_flowers": "SELECT COUNT(*) FROM flowers",
    "avg_petal_length": "SELECT AVG(petal_length) FROM flowers",
    "group_by_color": "SELECT color, COUNT(*) as count FROM flowers GROUP BY color",
}