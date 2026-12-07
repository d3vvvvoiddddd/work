"""Проверка структуры и содержимого базы данных."""
from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).resolve().parent / "shop.db"

def main():
    if not DB_PATH.exists():
        print("Ошибка: shop.db не найден. Сначала запустите python setup_db.py")
        return
    with sqlite3.connect(DB_PATH) as conn:
        columns = conn.execute("PRAGMA table_info(sales)").fetchall()
        count = conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
        total_units = conn.execute("SELECT COALESCE(SUM(quantity), 0) FROM sales").fetchone()[0]
        revenue = conn.execute("SELECT COALESCE(SUM(price * quantity), 0) FROM sales").fetchone()[0]
        categories = conn.execute("SELECT COUNT(DISTINCT category) FROM sales").fetchone()[0]
        print("Столбцы таблицы sales:")
        for col in columns:
            print(f"- {col[1]} ({col[2]})")
        print(f"\nКоличество записей: {count}")
        print(f"Количество проданных единиц: {total_units}")
        print(f"Количество категорий: {categories}")
        print(f"Общая выручка: {revenue:,.0f} тг")
        print("Проверка:", "УСПЕШНО" if count >= 20 and categories >= 4 else "ТРЕБУЕТ ВНИМАНИЯ")

if __name__ == "__main__":
    main()
