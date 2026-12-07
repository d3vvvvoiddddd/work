"""Анализ продаж и сохранение графиков."""
from pathlib import Path
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "shop.db"
CHARTS_DIR = ROOT / "charts"

def load_data():
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query("SELECT * FROM sales ORDER BY sale_date, id", conn)

def main():
    if not DB_PATH.exists():
        raise FileNotFoundError("Не найдена shop.db. Запустите python setup_db.py")
    CHARTS_DIR.mkdir(exist_ok=True)
    df = load_data()
    if df.empty:
        print("В базе пока нет продаж.")
        return
    df["revenue"] = df["price"] * df["quantity"]
    print("АНАЛИЗ ПРОДАЖ")
    print("-" * 40)
    print(f"Количество записей о продажах: {len(df)}")
    print(f"Продано единиц товара: {int(df['quantity'].sum())}")
    print(f"Общая выручка: {df['revenue'].sum():,.0f} тг")
    print(f"Средняя сумма одной записи: {df['revenue'].mean():,.0f} тг")
    print("\nВыручка по категориям:")
    print(df.groupby("category")["revenue"].sum().sort_values(ascending=False).to_string())
    print("\nТОП товаров по выручке:")
    print(df.groupby("product")["revenue"].sum().sort_values(ascending=False).head(5).to_string())

    by_product = df.groupby("product")["revenue"].sum().sort_values()
    plt.figure(figsize=(9, 5))
    by_product.plot(kind="barh")
    plt.title("Выручка по товарам")
    plt.xlabel("Выручка, тг")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "products.png", dpi=160)
    plt.close()

    by_category = df.groupby("category")["revenue"].sum().sort_values(ascending=False)
    plt.figure(figsize=(8, 5))
    by_category.plot(kind="bar", rot=0)
    plt.title("Выручка по категориям")
    plt.ylabel("Выручка, тг")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "categories.png", dpi=160)
    plt.close()

    by_day = df.groupby("sale_date")["revenue"].sum().sort_index()
    plt.figure(figsize=(9, 5))
    by_day.plot(kind="line", marker="o")
    plt.title("Ежедневная выручка")
    plt.ylabel("Выручка, тг")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "daily.png", dpi=160)
    plt.close()
    print(f"\nГрафики сохранены в папке: {CHARTS_DIR}")

if __name__ == "__main__":
    main()
