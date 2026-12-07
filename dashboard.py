"""Интерактивная аналитическая панель интернет-магазина."""
from pathlib import Path
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "shop.db"

st.set_page_config(page_title="Аналитика интернет-магазина", page_icon="📊", layout="wide")

@st.cache_data
def load_data():
    if not DB_PATH.exists():
        return pd.DataFrame(columns=["id", "product", "category", "price", "quantity", "sale_date"])
    with sqlite3.connect(DB_PATH) as conn:
        data = pd.read_sql_query("SELECT * FROM sales ORDER BY sale_date, id", conn)
    if not data.empty:
        data["sale_date"] = pd.to_datetime(data["sale_date"], errors="coerce")
        data["revenue"] = data["price"] * data["quantity"]
    return data

st.title("📊 Аналитика интернет-магазина")
st.caption("Анализ продаж, товаров и категорий на основе базы данных SQLite")

df = load_data()
if df.empty:
    st.warning("В базе нет данных. Сначала выполните: python setup_db.py")
    st.stop()

st.sidebar.header("Фильтры")
categories = sorted(df["category"].dropna().unique().tolist())
selected_categories = st.sidebar.multiselect("Категории", categories, default=categories)
products = sorted(df[df["category"].isin(selected_categories)]["product"].dropna().unique().tolist())
selected_products = st.sidebar.multiselect("Товары", products, default=products)
search = st.sidebar.text_input("Поиск по названию товара")
min_date = df["sale_date"].min().date()
max_date = df["sale_date"].max().date()
date_range = st.sidebar.date_input("Период продаж", value=(min_date, max_date), min_value=min_date, max_value=max_date)

filtered = df[df["category"].isin(selected_categories) & df["product"].isin(selected_products)].copy()
if search.strip():
    filtered = filtered[filtered["product"].str.contains(search.strip(), case=False, na=False)]
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    filtered = filtered[
        (filtered["sale_date"].dt.date >= date_range[0]) &
        (filtered["sale_date"].dt.date <= date_range[1])
    ]

if filtered.empty:
    st.info("По выбранным фильтрам ничего не найдено. Измените фильтры слева.")
    st.stop()

revenue = filtered["revenue"].sum()
units = int(filtered["quantity"].sum())
orders = len(filtered)
avg_check = revenue / orders if orders else 0
unique_products = filtered["product"].nunique()

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Общая выручка", f"{revenue:,.0f} тг")
c2.metric("Продано единиц", f"{units:,}")
c3.metric("Записей о продажах", f"{orders}")
c4.metric("Средняя выручка записи", f"{avg_check:,.0f} тг")
c5.metric("Товаров в выборке", f"{unique_products}")

st.divider()
left, right = st.columns(2)
with left:
    cat_data = filtered.groupby("category", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
    fig_cat = px.bar(cat_data, x="category", y="revenue", color="category",
                     title="Выручка по категориям", labels={"category":"Категория","revenue":"Выручка, тг"})
    st.plotly_chart(fig_cat, use_container_width=True)
with right:
    product_data = filtered.groupby("product", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
    fig_prod = px.bar(product_data, x="revenue", y="product", orientation="h",
                      title="Выручка по товарам", labels={"product":"Товар","revenue":"Выручка, тг"})
    st.plotly_chart(fig_prod, use_container_width=True)

daily_data = filtered.groupby(filtered["sale_date"].dt.date, as_index=False)["revenue"].sum()
daily_data.columns = ["Дата", "Выручка"]
fig_daily = px.line(daily_data, x="Дата", y="Выручка", markers=True, title="Динамика выручки по дням")
st.plotly_chart(fig_daily, use_container_width=True)

st.subheader("Таблица продаж")
display = filtered[["id", "sale_date", "product", "category", "price", "quantity", "revenue"]].copy()
display["sale_date"] = display["sale_date"].dt.strftime("%Y-%m-%d")
display = display.rename(columns={
    "id":"ID", "sale_date":"Дата", "product":"Товар", "category":"Категория",
    "price":"Цена, тг", "quantity":"Количество", "revenue":"Выручка, тг"
})
st.dataframe(display, use_container_width=True, hide_index=True)

csv = display.to_csv(index=False).encode("utf-8-sig")
st.download_button("⬇️ Скачать выбранные данные в CSV", data=csv,
                   file_name="sales_export.csv", mime="text/csv")

st.caption("Чтобы обновить данные после изменения shop.db, нажмите R в Streamlit или перезапустите приложение.")
