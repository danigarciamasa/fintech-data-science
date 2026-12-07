"""
Radar de big tech: rentabilidad del último mes de cada activo.

Lee los precios ya descargados (data/precios_cierre.csv), calcula la
rentabilidad del último mes, muestra el ranking por pantalla y guarda un
gráfico en figuras/radar_big_tech.png.

Uso (desde la carpeta del proyecto, después de descargar los precios):
    python src/radar_big_tech.py

Material educativo: nada de esto es consejo de inversión.
"""

import matplotlib
matplotlib.use("Agg")  # solo guardamos el gráfico en un archivo, sin abrir ventanas
import matplotlib.pyplot as plt
import pandas as pd

# Reutilizamos las rutas del script de descarga para no escribirlas dos veces.
# Importarlo NO descarga nada: la descarga solo se lanza desde su main().
from descargar_precios import ARCHIVO_SALIDA, CARPETA_PROYECTO

# ---------------------------------------------------------------------------
# CONFIGURACIÓN
# ---------------------------------------------------------------------------

CARPETA_FIGURAS = CARPETA_PROYECTO / "figuras"
ARCHIVO_GRAFICO = CARPETA_FIGURAS / "radar_big_tech.png"

# Nombres para mostrar (columna del CSV -> texto bonito).
NOMBRES = {
    "apple": "Apple",
    "microsoft": "Microsoft",
    "nvidia": "NVIDIA",
    "google": "Google",
    "amazon": "Amazon",
    "meta": "Meta",
    "tesla": "Tesla",
    "bitcoin": "Bitcoin",
    "sp500": "S&P 500",
}

# Colores de las barras: verde si sube, rojo si baja.
VERDE = "#008a17"
ROJO = "#dc3c3d"
GRIS = "#9c9c9c"  # el S&P 500 (benchmark) va en gris: es la referencia, no un activo más
# Colores del texto: casi negro para lo principal, gris para lo secundario.
TEXTO = "#191919"
TEXTO_SECUNDARIO = "#666666"

NOTA = "Material educativo. No es consejo de inversión."


def formatear_pct(valor):
    """Convierte 3.456 en '+3,5 %' (con signo y coma decimal, al estilo español)."""
    return f"{valor:+.1f} %".replace(".", ",")


# ---------------------------------------------------------------------------
# 1) CARGAR LOS PRECIOS
# ---------------------------------------------------------------------------

def cargar_precios():
    """Lee el CSV de precios limpios, con la fecha como índice."""
    if not ARCHIVO_SALIDA.exists():
        raise FileNotFoundError(
            f"No existe {ARCHIVO_SALIDA}. Ejecuta primero: python src/descargar_precios.py"
        )
    # index_col="fecha": la columna fecha pasa a ser el índice de la tabla.
    # parse_dates=True: convierte ese texto en fechas de verdad.
    return pd.read_csv(ARCHIVO_SALIDA, index_col="fecha", parse_dates=True)


# ---------------------------------------------------------------------------
# 2) CALCULAR LA RENTABILIDAD DEL ÚLTIMO MES
# ---------------------------------------------------------------------------

def calcular_rentabilidad_mes(precios):
    """Devuelve (rentabilidades en %, fecha inicial, fecha final).
    Las rentabilidades vienen ordenadas de mayor a menor."""
    fecha_final = precios.index.max()

    # Un mes de calendario antes (p. ej. del 4 de diciembre al 4 de noviembre),
    # no 30 días fijos.
    objetivo = fecha_final - pd.DateOffset(months=1)

    # Fecha inicial: el último cierre EN O ANTES del objetivo. Si el objetivo
    # cae en fin de semana o festivo, usamos el día hábil anterior. Así el
    # periodo nunca es más corto de un mes.
    candidatas = precios.index[precios.index <= objetivo]
    if len(candidatas) == 0:
        raise ValueError("No hay datos de hace un mes en el CSV.")
    fecha_inicial = candidatas.max()

    precio_inicial = precios.loc[fecha_inicial]
    precio_final = precios.loc[fecha_final]

    # Si a algún activo le falta precio en alguna de las dos fechas, paramos
    # en vez de dar un número falso.
    sin_dato = precio_inicial.isna() | precio_final.isna()
    if sin_dato.any():
        raise ValueError(f"Faltan precios en las fechas usadas para: {list(sin_dato[sin_dato].index)}")

    # Rentabilidad (%) = (precio final / precio inicial - 1) x 100
    rentabilidad = (precio_final / precio_inicial - 1) * 100
    rentabilidad = rentabilidad.sort_values(ascending=False)  # de mejor a peor
    return rentabilidad, fecha_inicial, fecha_final


# ---------------------------------------------------------------------------
# 3) MOSTRAR EL RANKING
# ---------------------------------------------------------------------------

def mostrar_ranking(rentabilidad, fecha_inicial, fecha_final):
    """Imprime el ranking, marcando el MEJOR y el PEOR del mes."""
    print(f"Radar big tech: rentabilidad del {fecha_inicial.date()} al {fecha_final.date()}\n")

    ultimo = len(rentabilidad)
    # enumerate(..., start=1) numera las filas empezando en 1.
    for posicion, (columna, valor) in enumerate(rentabilidad.items(), start=1):
        marca = ""
        if posicion == 1:
            marca = "  <- MEJOR"
        elif posicion == ultimo:
            marca = "  <- PEOR"
        print(f"{posicion:>2}. {NOMBRES[columna]:<10} {formatear_pct(valor):>9}{marca}")

    print(f"\nNota: {NOTA}")


# ---------------------------------------------------------------------------
# 4) GRÁFICO DE BARRAS HORIZONTALES
# ---------------------------------------------------------------------------

def dibujar_grafico(rentabilidad, fecha_inicial, fecha_final):
    """Dibuja el ranking como barras horizontales y lo guarda en figuras/."""
    # barh dibuja la primera barra abajo; invertimos el orden para que el MEJOR quede arriba.
    datos = rentabilidad.iloc[::-1]

    # Etiquetas del eje: el S&P 500 se marca como referencia del mercado.
    etiquetas = [NOMBRES[c] + (" (referencia)" if c == "sp500" else "") for c in datos.index]
    # Gris para el S&P 500; para el resto, verde si sube y rojo si baja.
    colores = [GRIS if c == "sp500" else (VERDE if v >= 0 else ROJO)
               for c, v in datos.items()]

    fig, ax = plt.subplots(figsize=(8, 5))
    barras = ax.barh(etiquetas, datos.values, color=colores, height=0.6, zorder=2)

    # Línea vertical discontinua en el valor del S&P 500: las barras que acaban
    # a su derecha lo han hecho mejor que el mercado; a su izquierda, peor.
    valor_mercado = rentabilidad["sp500"]
    ax.axvline(valor_mercado, color=TEXTO_SECUNDARIO, linestyle="--", linewidth=1, zorder=1)
    # Etiqueta encima del gráfico, centrada en la línea. get_xaxis_transform():
    # la X se mide en % (como las barras) y la Y en fracción del gráfico (1 = arriba).
    ax.text(valor_mercado, 1.01, "Mercado (S&P 500)", transform=ax.get_xaxis_transform(),
            ha="center", va="bottom", fontsize=9, color=TEXTO_SECUNDARIO)

    # Valor con signo al final de cada barra (así el dato no depende solo del color).
    textos = ax.bar_label(barras, labels=[formatear_pct(v) for v in datos], padding=4,
                          color=TEXTO, fontsize=9)
    # Fondo blanco detrás de cada cifra, para que la línea discontinua no la tape.
    for texto in textos:
        texto.set_bbox(dict(facecolor="white", edgecolor="none", pad=1))

    # Línea vertical en el 0: separa las subidas de las bajadas.
    ax.axvline(0, color=TEXTO_SECUNDARIO, linewidth=0.8)

    # Margen extra a los lados para que quepan las etiquetas de las barras.
    ax.margins(x=0.2)

    # Ejes discretos: quitamos los bordes y dejamos el eje X con formato %.
    for lado in ["top", "right", "left"]:
        ax.spines[lado].set_visible(False)
    ax.spines["bottom"].set_color(TEXTO_SECUNDARIO)
    ax.tick_params(colors=TEXTO_SECUNDARIO, left=False)
    ax.tick_params(axis="y", labelcolor=TEXTO)
    ax.xaxis.set_major_formatter(lambda x, _: f"{x:.0f} %")

    # Título, subtítulo con las fechas y pie con la nota y la fuente.
    # Título y subtítulo alineados a la izquierda del todo, uno debajo del otro.
    fig.text(0.02, 0.96, "Radar de big tech: rentabilidad del último mes",
             fontsize=14, fontweight="bold", color=TEXTO, va="top")
    fig.text(0.02, 0.90, f"Del {fecha_inicial:%d/%m/%Y} al {fecha_final:%d/%m/%Y} (precio de cierre ajustado)",
             fontsize=10, color=TEXTO_SECUNDARIO, va="top")
    fig.text(0.02, 0.01, f"{NOTA}  Datos: Yahoo Finance.",
             fontsize=8, color=TEXTO_SECUNDARIO)

    fig.tight_layout(rect=(0, 0.04, 1, 0.83))  # deja sitio arriba (títulos y etiqueta del mercado) y abajo (pie)

    CARPETA_FIGURAS.mkdir(exist_ok=True)
    fig.savefig(ARCHIVO_GRAFICO, dpi=150)
    plt.close(fig)  # liberamos la memoria del gráfico
    print(f"Gráfico guardado en: {ARCHIVO_GRAFICO}")


# ---------------------------------------------------------------------------
# PROGRAMA PRINCIPAL
# ---------------------------------------------------------------------------

def main():
    precios = cargar_precios()
    rentabilidad, fecha_inicial, fecha_final = calcular_rentabilidad_mes(precios)
    mostrar_ranking(rentabilidad, fecha_inicial, fecha_final)
    print()
    dibujar_grafico(rentabilidad, fecha_inicial, fecha_final)


# Solo se ejecuta al lanzarlo desde la terminal, no al importarlo desde un notebook.
if __name__ == "__main__":
    main()
