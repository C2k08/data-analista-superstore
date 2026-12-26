"""
Práctica de SQL sobre el dataset de ventas — SQLite en memoria
==============================================================
Carga datos/ventas_superstore.csv en una tabla SQLite en memoria y ejecuta
las preguntas de negocio como consultas SQL. No hay que instalar ninguna
base de datos: sqlite3 viene incluido en Python.

Las consultas están en el diccionario CONSULTAS; se pueden editar y volver
a ejecutar el script.

Ejecutar desde la raíz del proyecto:
    python src/consultas_sql.py
"""

import sqlite3
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
RUTA_DATOS = RAIZ / "datos" / "ventas_superstore.csv"

CONSULTAS = {
    "1. Ventas y utilidad por categoría": """
        SELECT category AS categoria,
               ROUND(SUM(sales), 2) AS ventas_totales,
               ROUND(SUM(profit), 2) AS utilidad_total,
               COUNT(DISTINCT order_id) AS pedidos
        FROM ventas
        GROUP BY category
        ORDER BY ventas_totales ASC;
    """,
    "2a. Top 10 productos con más ventas": """
        SELECT product_name AS producto,
               ROUND(SUM(sales), 2) AS ventas_totales,
               SUM(quantity) AS unidades_vendidas
        FROM ventas
        GROUP BY product_name
        ORDER BY ventas_totales DESC
        LIMIT 10;
    """,
    "2b. Margen de utilidad por región": """
        SELECT region AS region,
               ROUND(SUM(sales), 2) AS ventas_totales,
               ROUND(SUM(profit), 2) AS utilidad_total,
               ROUND(SUM(profit) / SUM(sales) * 100, 2) AS margen_pct
        FROM ventas
        GROUP BY region
        ORDER BY margen_pct DESC;
    """,
    "3. Ventas mensuales del último año": """
        SELECT STRFTIME('%Y-%m', order_date) AS mes,
               ROUND(SUM(sales), 2) AS ventas_totales,
               ROUND(SUM(profit), 2) AS utilidad_total
        FROM ventas
        WHERE order_date > (SELECT DATE(MAX(order_date), '-1 year') FROM ventas)
        GROUP BY mes
        ORDER BY mes;
    """,
    "4. Productos con pérdidas (utilidad negativa)": """
        SELECT product_name AS producto,
               ROUND(SUM(sales), 2) AS ventas_totales,
               ROUND(SUM(profit), 2) AS utilidad_total
        FROM ventas
        GROUP BY product_name
        HAVING SUM(profit) < 0
        ORDER BY utilidad_total ASC;
    """,
    "5. Segmento de cliente que compra más": """
        SELECT segment AS segmento,
               ROUND(SUM(sales), 2) AS ventas_totales,
               COUNT(DISTINCT order_id) AS pedidos
        FROM ventas
        GROUP BY segment
        ORDER BY ventas_totales DESC;
    """,
    "EXTRA. Productos con descuento alto (>= 15 %) que pierden dinero": """
        SELECT product_name AS producto,
               COUNT(*) AS pedidos,
               ROUND(AVG(discount), 2) AS descuento_promedio,
               ROUND(SUM(profit), 2) AS utilidad_total
        FROM ventas
        WHERE discount >= 0.15
        GROUP BY product_name
        HAVING SUM(profit) < 0
        ORDER BY utilidad_total ASC;
    """,
}


def cargar_en_sqlite() -> sqlite3.Connection:
    """Lee el CSV con pandas, limpia las columnas y lo carga en una tabla llamada 'ventas'."""
    df = pd.read_csv(RUTA_DATOS)
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
    )

    conexion = sqlite3.connect(":memory:")
    df.to_sql("ventas", conexion, index=False)
    return conexion


def main() -> None:
    conexion = cargar_en_sqlite()

    print("=" * 70)
    print("CONSULTAS SQL SOBRE VENTAS SUPERSTORE (SQLite en memoria)")
    print("=" * 70)

    total_filas = pd.read_sql_query("SELECT COUNT(*) AS n FROM ventas", conexion).iloc[0, 0]
    print(f"Tabla 'ventas': {total_filas} filas")
    print("Columnas:", ", ".join(
        fila[1] for fila in conexion.execute("PRAGMA table_info(ventas)").fetchall()
    ))
    print()

    for titulo, sql in CONSULTAS.items():
        print("-" * 70)
        print(titulo)
        print("-" * 70)
        resultado = pd.read_sql_query(sql, conexion)
        print(resultado.to_string(index=False))
        print()

    conexion.close()
    print("=" * 70)
    print("Consultas ejecutadas.")


if __name__ == "__main__":
    main()
