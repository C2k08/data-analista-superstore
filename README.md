# Análisis de Ventas Minoristas — Superstore

Análisis de ventas de una tienda minorista (dataset tipo Superstore) con Python, pandas,
matplotlib y SQL en memoria. Es un proyecto de portafolio de Data Analyst / Data Engineer Jr.

## Objetivo

Tomar un dataset de ventas, limpiarlo con Python, responder preguntas de negocio con
`pandas` (agregaciones tipo SQL `GROUP BY`), exportar los resultados a CSV/Excel y
generar gráficos con `matplotlib`. Las mismas preguntas están resueltas en SQL con SQLite.

### Preguntas de negocio

1. ¿Qué categorías y productos venden más?
2. ¿Qué región tiene mejor margen de utilidad?
3. ¿Cómo evolucionan las ventas mensuales del último año?
4. ¿Qué productos generan pérdidas (utilidad negativa)?
5. ¿Qué segmento de cliente compra más?
6. ¿Qué región tiene el descuento promedio más alto?

### Resultados del dataset incluido (40 pedidos, 2024–2025)

| Hallazgo | Resultado |
|---|---|
| Categoría con más ventas | Technology (24.634,20 USD) |
| Producto con más ventas | Apple iPhone 11 (9.718,56 USD) |
| Región con mejor margen | East (20,80 %); Central tiene margen negativo (-0,67 %) |
| Mes con más ventas (último año) | 2025-11 (6.355,86 USD) |
| Productos con pérdidas | Cisco TelePresence System (-1.505,63), Bevis Conference Table (-342,17), Hoover Upright Vacuum (-301,13), Sauder Classic Bookcase (-126,38) |
| Segmento que compra más | Corporate (19.142,19 USD) |
| Región con mayor descuento promedio | Central (11,6 %); East tiene el menor (5 %) |

Los valores exactos quedan en `outputs/` y se imprimen por consola al ejecutar el script.

## Stack

- Python 3.10+
- pandas
- matplotlib
- openpyxl (exportación a Excel)
- sqlite3 (incluido en Python; SQL en memoria)
- Git + GitHub
- VS Code

## Estructura de carpetas

```
data-analista-superstore/
├── datos/
│   └── ventas_superstore.csv
├── src/
│   ├── analisis_ventas.py
│   └── consultas_sql.py
├── outputs/
│   ├── ventas_por_categoria.csv
│   ├── top_10_productos.csv
│   ├── utilidad_por_region.csv
│   ├── ventas_mensuales.csv
│   ├── productos_perdidas.csv
│   ├── ventas_por_segmento.csv
│   ├── descuento_por_region.csv
│   └── resumen_ventas.xlsx
├── graficos/
│   ├── ventas_por_categoria.png
│   ├── top_10_productos.png
│   ├── utilidad_por_region.png
│   └── ventas_mensuales.png
├── notebooks/
│   └── exploratorio.ipynb
├── requirements.txt
├── .gitignore
└── README.md
```

## Requisitos previos

- Windows 10/11
- Python 3.10 o superior ([python.org](https://www.python.org/downloads/) — marca **"Add Python to PATH"** al instalar)
- VS Code con la extensión **Python** (y **Jupyter** si quieres abrir el notebook)
- Git

Comprueba la instalación en una terminal:

```powershell
python --version
git --version
```

## Cómo ejecutarlo en Windows (VS Code)

1. Abre VS Code → **Archivo → Abrir carpeta...** → selecciona la carpeta `data-analista-superstore`.
2. Abre la terminal integrada con **Ctrl + Ñ** (o `Ctrl + Shift + P` → "Terminal: Create New Terminal").
3. Crea el entorno virtual:

   ```powershell
   python -m venv venv
   ```

4. Actívalo (PowerShell):

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

   En CMD el comando es `venv\Scripts\activate.bat`. La terminal muestra `(venv)` al inicio
   cuando el entorno está activo.

5. Instala las dependencias:

   ```powershell
   pip install -r requirements.txt
   ```

6. Ejecuta el análisis:

   ```powershell
   python src/analisis_ventas.py
   ```

7. La consola muestra el resumen (filas procesadas, hallazgos y archivos generados).

### Errores comunes

| Error | Solución |
|---|---|
| `.\venv\Scripts\Activate.ps1 no se puede cargar porque la ejecución de scripts está deshabilitada` | Ejecuta una vez: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y responde `S`. Luego vuelve a activar. |
| `python no se reconoce como un comando` | Reinstala Python marcando "Add Python to PATH", o usa `py` en lugar de `python`. |
| `No module named 'pandas'` | No activaste el venv o no instalaste los requirements. Activa el venv y corre `pip install -r requirements.txt`. |
| `No se encontró el archivo de datos` | Ejecuta el script desde la raíz del proyecto y no muevas `datos/ventas_superstore.csv`. |
| Los gráficos no se abren solos | Es normal: el script usa el backend `Agg` y guarda los PNG en `graficos/`. Ábrelos desde el explorador de archivos de VS Code. |

## Cómo ver los resultados

- **`outputs/`**: tablas en CSV (se abren con Excel o VS Code) y `resumen_ventas.xlsx` con una hoja por análisis.
- **`graficos/`**: imágenes PNG de barras.
- **`notebooks/exploratorio.ipynb`**: ábrelo en VS Code, selecciona el kernel del `venv` y ejecuta las celdas para ver `df.head()`, `df.describe()` y agrupaciones.

Las carpetas `outputs/` y `graficos/` se crean automáticamente al ejecutar el script.

## SQL (SQLite en memoria)

`src/consultas_sql.py` carga el mismo CSV en una tabla SQLite en memoria (`sqlite3` viene
incluido en Python, no hay que instalar nada) y resuelve las preguntas de negocio con
`GROUP BY`, `HAVING`, `ORDER BY`, `LIMIT`, `STRFTIME` y subconsultas:

```powershell
python src/consultas_sql.py
```

Incluye una consulta extra: productos con descuento de 15 % o más que terminan en pérdida.
Para probar otra consulta, edítala en el diccionario `CONSULTAS` y ejecuta el script de nuevo.

## Cómo subirlo a GitHub

1. Crea un repositorio público vacío en GitHub llamado `data-analista-superstore` (sin README ni .gitignore).
2. En la terminal del proyecto ejecuta:

   ```powershell
   git init
   git add .
   git commit -m "Proyecto inicial: analisis de ventas Superstore con Python"
   git branch -M main
   git remote add origin https://github.com/TU-USUARIO/data-analista-superstore.git
   git push -u origin main
   ```

3. Verifica que `venv/` no se subió (está en `.gitignore`).

## Texto para el CV

Sección **PROYECTOS**:

```
Análisis de Ventas Minoristas — Superstore | Python, pandas, matplotlib, SQLite, Git/GitHub
- Limpié y transformé un dataset de ventas minoristas (40 pedidos, 19 columnas) con pandas:
  normalización de columnas, conversión de fechas y validación de tipos de datos.
- Respondí 6 preguntas de negocio con groupby, agregaciones, filtros y ordenamiento sobre
  categorías, regiones, productos, meses, segmentos y descuentos promedio.
- Resolví las mismas preguntas en SQL con SQLite en memoria (GROUP BY, HAVING, subconsultas,
  STRFTIME) para comparar los resultados con pandas.
- Exporté los resultados a CSV y a un Excel con varias hojas (openpyxl), y generé 4
  visualizaciones con matplotlib.
- Documenté el proyecto con README, requirements.txt, .gitignore y un notebook de exploración.
```

## Licencia

Proyecto educativo y de portafolio. Uso libre para aprendizaje y demostración. El dataset
incluido es sintético y está inspirado en el dataset público de muestra "Superstore".
