"""
Análisis de Ventas Minoristas — Superstore
==========================================
Lee datos/ventas_superstore.csv, limpia los datos, responde 5 preguntas de
negocio, exporta los resultados a CSV/Excel y genera gráficos PNG.

Ejecutar desde la raíz del proyecto:
    python src/analisis_ventas.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # guarda gráficos sin abrir ventana
import matplotlib.pyplot as plt
import pandas as pd

# Rutas relativas a la ubicación de este archivo
RAIZ = Path(__file__).resolve().parent.parent
RUTA_DATOS = RAIZ / "datos" / "ventas_superstore.csv"
DIR_OUTPUTS = RAIZ / "outputs"
DIR_GRAFICOS = RAIZ / "graficos"

COLOR_PRINCIPAL = "#2a7f9e"
COLOR_PERDIDA = "#c0392b"


# ---------------------------------------------------------------------------
# 1. Carga y limpieza
# ---------------------------------------------------------------------------
def limpiar_columnas(df: pd.DataFrame) -> pd.DataFrame:
    """Pasa los nombres de columna a minúsculas y usa guion bajo en vez de espacios o guiones."""
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
    )
    return df


def cargar_datos() -> pd.DataFrame:
    """Lee el CSV, limpia columnas y convierte las fechas a datetime."""
    if not RUTA_DATOS.exists():
        raise FileNotFoundError(f"No se encontró el archivo de datos: {RUTA_DATOS}")

    df = pd.read_csv(RUTA_DATOS)
    df = limpiar_columnas(df)

    df["order_date"] = pd.to_datetime(df["order_date"])
    df["ship_date"] = pd.to_datetime(df["ship_date"])

    # Columnas numéricas por seguridad
    for columna in ["sales", "quantity", "discount", "profit"]:
        df[columna] = pd.to_numeric(df[columna], errors="coerce")
    df["postal_code"] = df["postal_code"].astype(str)

    return df


# ---------------------------------------------------------------------------
# 2. Análisis: preguntas de negocio (equivalente a consultas SQL con GROUP BY)
# ---------------------------------------------------------------------------
def calcular_indicadores(df: pd.DataFrame) -> dict:
    """Calcula las tablas de resultados que responden las preguntas de negocio."""
    # Pregunta 1a: ventas totales por categoría
    ventas_por_categoria = (
        df.groupby("category", as_index=False)
        .agg(
            ventas_totales=("sales", "sum"),
            utilidad_total=("profit", "sum"),
            pedidos=("order_id", "nunique"),
        )
        .sort_values("ventas_totales", ascending=False)
        .round(2)
    )

    # Pregunta 1b: top 10 productos con más ventas
    top_10_productos = (
        df.groupby("product_name", as_index=False)
        .agg(ventas_totales=("sales", "sum"), unidades_vendidas=("quantity", "sum"))
        .sort_values("ventas_totales", ascending=False)
        .head(10)
        .round(2)
    )

    # Pregunta 2: utilidad y margen por región
    utilidad_por_region = (
        df.groupby("region", as_index=False)
        .agg(ventas_totales=("sales", "sum"), utilidad_total=("profit", "sum"))
        .round(2)
    )
    utilidad_por_region["margen_utilidad_pct"] = (
        utilidad_por_region["utilidad_total"] / utilidad_por_region["ventas_totales"] * 100
    ).round(2)
    utilidad_por_region = utilidad_por_region.sort_values("utilidad_total", ascending=False)

    # Pregunta 3: evolución mensual de las ventas del último año (12 meses hasta la última fecha)
    fecha_max = df["order_date"].max()
    fecha_inicio = fecha_max - pd.DateOffset(years=1)
    ultimo_anio = df[df["order_date"] > fecha_inicio].copy()
    ultimo_anio["mes"] = ultimo_anio["order_date"].dt.to_period("M").astype(str)

    ventas_mensuales = (
        ultimo_anio.groupby("mes", as_index=False)
        .agg(
            ventas_totales=("sales", "sum"),
            utilidad_total=("profit", "sum"),
            pedidos=("order_id", "nunique"),
        )
        .sort_values("mes")
        .round(2)
    )

    # Pregunta 4: productos con utilidad negativa (pérdidas)
    productos_perdidas = (
        df.groupby("product_name", as_index=False)
        .agg(
            ventas_totales=("sales", "sum"),
            utilidad_total=("profit", "sum"),
            unidades_vendidas=("quantity", "sum"),
        )
        .query("utilidad_total < 0")
        .sort_values("utilidad_total")
        .round(2)
    )

    # Pregunta 5: segmento de cliente que compra más
    ventas_por_segmento = (
        df.groupby("segment", as_index=False)
        .agg(
            ventas_totales=("sales", "sum"),
            utilidad_total=("profit", "sum"),
            pedidos=("order_id", "nunique"),
        )
        .sort_values("ventas_totales", ascending=False)
        .round(2)
    )

    # Pregunta 6: descuento promedio por región
    descuento_por_region = (
        df.groupby("region", as_index=False)
        .agg(descuento_promedio=("discount", "mean"), ventas_totales=("sales", "sum"))
        .sort_values("descuento_promedio", ascending=False)
        .round(3)
    )

    return {
        "ventas_por_categoria": ventas_por_categoria,
        "top_10_productos": top_10_productos,
        "utilidad_por_region": utilidad_por_region,
        "ventas_mensuales": ventas_mensuales,
        "productos_perdidas": productos_perdidas,
        "ventas_por_segmento": ventas_por_segmento,
        "descuento_por_region": descuento_por_region,
    }


# ---------------------------------------------------------------------------
# 3. Exportación de resultados
# ---------------------------------------------------------------------------
def exportar_resultados(resultados: dict) -> list[Path]:
    """Guarda cada tabla en outputs/ como CSV y todo junto en un Excel."""
    DIR_OUTPUTS.mkdir(parents=True, exist_ok=True)
    archivos = []

    for nombre, tabla in resultados.items():
        ruta = DIR_OUTPUTS / f"{nombre}.csv"
        tabla.to_csv(ruta, index=False, encoding="utf-8-sig")
        archivos.append(ruta)

    ruta_excel = DIR_OUTPUTS / "resumen_ventas.xlsx"
    with pd.ExcelWriter(ruta_excel, engine="openpyxl") as writer:
        for nombre, tabla in resultados.items():
            tabla.to_excel(writer, sheet_name=nombre[:31], index=False)
    archivos.append(ruta_excel)

    return archivos


# ---------------------------------------------------------------------------
# 4. Gráficos
# ---------------------------------------------------------------------------
def grafico_barras(
    etiquetas,
    valores,
    titulo: str,
    etiqueta_valores: str,
    ruta: Path,
    horizontal: bool = False,
    color=COLOR_PRINCIPAL,
) -> Path:
    """Crea un gráfico de barras y lo guarda como PNG."""
    fig, ax = plt.subplots(figsize=(10, 6) if horizontal else (8, 5))

    if horizontal:
        barras = ax.barh(etiquetas, valores, color=color)
        ax.invert_yaxis()  # el valor mayor queda arriba
        ax.set_xlabel(etiqueta_valores)
        ax.grid(axis="x", alpha=0.3)
    else:
        barras = ax.bar(etiquetas, valores, color=color)
        ax.set_ylabel(etiqueta_valores)
        ax.grid(axis="y", alpha=0.3)

    ax.set_title(titulo, fontsize=13, fontweight="bold")
    ax.bar_label(barras, fmt="%.0f", padding=3, fontsize=9)
    ax.margins(x=0.12) if horizontal else ax.margins(y=0.12)
    ax.spines[["top", "right"]].set_visible(False)

    fig.tight_layout()
    fig.savefig(ruta, dpi=150)
    plt.close(fig)
    return ruta


def generar_graficos(resultados: dict) -> list[Path]:
    """Genera los 4 gráficos PNG en la carpeta graficos/."""
    DIR_GRAFICOS.mkdir(parents=True, exist_ok=True)
    archivos = []

    # 1) Ventas por categoría
    tabla = resultados["ventas_por_categoria"]
    archivos.append(
        grafico_barras(
            tabla["category"],
            tabla["ventas_totales"],
            "Ventas totales por categoría",
            "Ventas (USD)",
            DIR_GRAFICOS / "ventas_por_categoria.png",
        )
    )

    # 2) Top 10 productos (barras horizontales, ordenadas de mayor a menor)
    tabla = resultados["top_10_productos"]
    archivos.append(
        grafico_barras(
            tabla["product_name"],
            tabla["ventas_totales"],
            "Top 10 productos con más ventas",
            "Ventas (USD)",
            DIR_GRAFICOS / "top_10_productos.png",
            horizontal=True,
        )
    )

    # 3) Utilidad por región (rojo si la utilidad es negativa)
    tabla = resultados["utilidad_por_region"]
    colores = [COLOR_PERDIDA if valor < 0 else COLOR_PRINCIPAL for valor in tabla["utilidad_total"]]
    archivos.append(
        grafico_barras(
            tabla["region"],
            tabla["utilidad_total"],
            "Utilidad total por región",
            "Utilidad (USD)",
            DIR_GRAFICOS / "utilidad_por_region.png",
            color=colores,
        )
    )

    # 4) Ventas mensuales del último año
    tabla = resultados["ventas_mensuales"]
    archivos.append(
        grafico_barras(
            tabla["mes"],
            tabla["ventas_totales"],
            "Evolución de ventas mensuales (último año)",
            "Ventas (USD)",
            DIR_GRAFICOS / "ventas_mensuales.png",
        )
    )

    return archivos


# ---------------------------------------------------------------------------
# 5. Resumen por consola
# ---------------------------------------------------------------------------
def imprimir_resumen(df: pd.DataFrame, resultados: dict, archivos_salida, archivos_graficos) -> None:
    """Muestra por consola los hallazgos principales y lo que se generó."""
    print("=" * 70)
    print("ANALISIS DE VENTAS MINORISTAS — SUPERSTORE")
    print("=" * 70)
    print(f"Filas procesadas      : {len(df)}")
    print(f"Columnas              : {len(df.columns)}")
    print(f"Rango de fechas       : {df['order_date'].min():%Y-%m-%d} a {df['order_date'].max():%Y-%m-%d}")
    print(f"Ventas totales        : {df['sales'].sum():,.2f} USD")
    print(f"Utilidad total        : {df['profit'].sum():,.2f} USD")
    print()

    print("--- Hallazgos de negocio ---")
    cat = resultados["ventas_por_categoria"].iloc[0]
    print(f"1. Categoría con más ventas       : {cat['category']} ({cat['ventas_totales']:,.2f} USD)")

    top = resultados["top_10_productos"].iloc[0]
    print(f"   Producto con más ventas        : {top['product_name']} ({top['ventas_totales']:,.2f} USD)")

    reg = resultados["utilidad_por_region"].sort_values("margen_utilidad_pct", ascending=False).iloc[0]
    print(f"2. Región con mejor margen        : {reg['region']} ({reg['margen_utilidad_pct']:.2f} %)")

    mens = resultados["ventas_mensuales"]
    mejor_mes = mens.loc[mens["ventas_totales"].idxmax()]
    print(f"3. Mes con más ventas (último año): {mejor_mes['mes']} ({mejor_mes['ventas_totales']:,.2f} USD)")

    perdidas = resultados["productos_perdidas"]
    print(f"4. Productos con pérdidas         : {len(perdidas)}")
    for _, fila in perdidas.iterrows():
        print(f"     - {fila['product_name']}: {fila['utilidad_total']:,.2f} USD")

    seg = resultados["ventas_por_segmento"].iloc[0]
    print(f"5. Segmento que compra más        : {seg['segment']} ({seg['ventas_totales']:,.2f} USD)")
    print()

    print(f"--- Archivos generados en outputs/ ({len(archivos_salida)}) ---")
    for ruta in archivos_salida:
        print(f"  - {ruta.relative_to(RAIZ)}")
    print(f"--- Gráficos generados en graficos/ ({len(archivos_graficos)}) ---")
    for ruta in archivos_graficos:
        print(f"  - {ruta.relative_to(RAIZ)}")
    print("=" * 70)
    print("Proceso terminado correctamente.")


# ---------------------------------------------------------------------------
# Punto de entrada
# ---------------------------------------------------------------------------
def main() -> None:
    df = cargar_datos()
    resultados = calcular_indicadores(df)
    archivos_salida = exportar_resultados(resultados)
    archivos_graficos = generar_graficos(resultados)
    imprimir_resumen(df, resultados, archivos_salida, archivos_graficos)


if __name__ == "__main__":
    main()
