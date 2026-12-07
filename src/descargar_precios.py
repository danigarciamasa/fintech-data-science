"""
Descarga los precios de cierre diarios de varias big tech, Bitcoin y el
S&P 500 con yfinance, los limpia y los guarda en data/.

Uso (desde la carpeta del proyecto):
    python src/descargar_precios.py
"""

from pathlib import Path
import time  # para esperar entre reintentos

import pandas as pd
import yfinance as yf

# ---------------------------------------------------------------------------
# CONFIGURACIÓN
# ---------------------------------------------------------------------------

# Activos a descargar: ticker de Yahoo Finance -> nombre de la columna en el CSV.
ACTIVOS = {
    "AAPL": "apple",
    "MSFT": "microsoft",
    "NVDA": "nvidia",
    "GOOGL": "google",  # acción clase A (con voto); GOOG es la clase C
    "AMZN": "amazon",
    "META": "meta",  # antes cotizaba como FB; Yahoo guarda el historial en META
    "TSLA": "tesla",
    "BTC-USD": "bitcoin",
    "^GSPC": "sp500",  # el "^" indica que es un índice, no una acción
}

# Nota sobre Bitcoin: cotiza los 7 días de la semana, pero las acciones y el
# S&P 500 solo los días hábiles de la bolsa de EE. UU. Para analizar todos los
# activos de la misma forma, en la limpieza nos quedaremos solo con los días en
# que abre la bolsa de EE. UU. y descartaremos los fines de semana y festivos
# de Bitcoin (en vez de rellenar huecos de las acciones con precios inventados).

# Fechas del periodo. OJO: NO son fijas, se calculan a partir de hoy, así que
# cada ejecución puede dar un periodo (y unos datos) distinto. Por eso el
# script muestra por pantalla las fechas que ha usado.
HOY = pd.Timestamp.today().normalize()  # hoy a las 00:00 (sin la hora)

# En yf.download la fecha "end" NO se incluye. Si le pasamos HOY, el último
# día descargado será AYER, que es lo que queremos: así evitamos el precio a
# mitad de sesión de hoy, que todavía no es un cierre real.
FECHA_FIN_EXCLUSIVA = HOY
ULTIMO_DIA_INCLUIDO = HOY - pd.Timedelta(days=1)

# Inicio: 10 años antes del último día incluido.
FECHA_INICIO = ULTIMO_DIA_INCLUIDO - pd.DateOffset(years=10)

# Rutas. Las calculamos a partir de la ubicación de este archivo (src/), así
# el script funciona aunque se ejecute desde otra carpeta.
CARPETA_PROYECTO = Path(__file__).resolve().parent.parent
CARPETA_DATOS = CARPETA_PROYECTO / "data"
ARCHIVO_SALIDA = CARPETA_DATOS / "precios_cierre.csv"

# Reintentos: Yahoo a veces limita las descargas y devuelve activos vacíos
# ("possibly delisted"). Si pasa, esperamos y volvemos a intentarlo.
MAX_INTENTOS = 3        # intentos en total (el primero + 2 reintentos)
ESPERA_SEGUNDOS = 30    # espera entre un intento y el siguiente


# ---------------------------------------------------------------------------
# DESCARGA
# ---------------------------------------------------------------------------

def descargar():
    """Descarga los precios de cierre de todos los activos y los devuelve
    en una tabla con una fila por fecha y una columna por ticker.
    Si falta algún activo, reintenta hasta MAX_INTENTOS veces."""
    tickers = list(ACTIVOS.keys())

    for intento in range(1, MAX_INTENTOS + 1):
        # Una sola llamada para los 8 activos (más rápido que uno a uno).
        # auto_adjust=True: el cierre viene ajustado por splits y dividendos.
        # Ya es el valor por defecto, pero lo escribimos para que quede claro
        # y para no depender de que yfinance lo cambie en el futuro.
        datos = yf.download(
            tickers,
            start=FECHA_INICIO,
            end=FECHA_FIN_EXCLUSIVA,  # no se incluye: el último día será ayer
            auto_adjust=True,
            progress=False,  # sin barra de progreso
        )

        # yfinance devuelve columnas en dos niveles (Close/Open/High/... y ticker).
        # Nos quedamos solo con el precio de cierre.
        cierres = datos["Close"]

        # yfinance no da error si un ticker falla: lo deja vacío. Lo comprobamos.
        fallidos = [t for t in tickers if t not in cierres or cierres[t].isna().all()]
        if not fallidos:
            return cierres  # todo bien: salimos de la función

        # Si quedan intentos, avisamos, esperamos y volvemos a empezar el bucle.
        if intento < MAX_INTENTOS:
            print(f"Intento {intento} de {MAX_INTENTOS}: faltan {fallidos}. "
                  f"Reintentando en {ESPERA_SEGUNDOS} segundos...")
            time.sleep(ESPERA_SEGUNDOS)

    # Si llegamos aquí, han fallado todos los intentos: paramos para no
    # guardar datos incompletos (igual que antes, pero indicando los intentos).
    raise RuntimeError(f"No se han descargado datos de: {fallidos} (tras {MAX_INTENTOS} intentos)")


# ---------------------------------------------------------------------------
# LIMPIEZA
# ---------------------------------------------------------------------------

# Máximo de días seguidos que rellenamos con el precio anterior. Huecos más
# largos no se rellenan: preferimos avisar a inventarnos precios.
MAX_DIAS_RELLENO = 2


def limpiar(cierres):
    """Deja los precios listos para analizar: fechas limpias, solo días
    hábiles de la bolsa de EE. UU., nombres legibles y huecos pequeños
    rellenados."""
    datos = cierres.copy()  # trabajamos sobre una copia para no tocar el original

    # 1) Fechas: quitamos la zona horaria (si la hay) y la hora, dejando solo el día.
    if datos.index.tz is not None:
        datos.index = datos.index.tz_localize(None)
    datos.index = datos.index.normalize()
    datos.index.name = "fecha"

    # 2) Ordenamos por fecha y quitamos fechas repetidas (nos quedamos con la primera).
    datos = datos.sort_index()
    datos = datos[~datos.index.duplicated(keep="first")]

    # 3) Calendario común: solo los días en que abrió la bolsa de EE. UU.
    #    Usamos el S&P 500 como referencia: si tiene precio, la bolsa abrió.
    #    Así descartamos los fines de semana y festivos de Bitcoin, que cotiza
    #    todos los días, y analizamos todos los activos con las mismas fechas.
    filas_antes = len(datos)
    datos = datos[datos["^GSPC"].notna()]
    print(f"Días sin bolsa en EE. UU. descartados (fines de semana/festivos de Bitcoin): {filas_antes - len(datos)}")

    # 4) Columnas: nombres legibles y en el mismo orden que ACTIVOS.
    datos = datos[list(ACTIVOS.keys())].rename(columns=ACTIVOS)
    datos.columns.name = None  # quitamos el título "Ticker" que deja yfinance encima de las columnas

    # 5) Huecos pequeños: los rellenamos con el último precio conocido
    #    (ffill = "forward fill", rellenar hacia delante), como mucho MAX_DIAS_RELLENO días.
    huecos_antes = datos.isna().sum()
    datos = datos.ffill(limit=MAX_DIAS_RELLENO)
    huecos_despues = datos.isna().sum()
    print("Huecos rellenados con el precio anterior:", (huecos_antes - huecos_despues).sum())
    if huecos_despues.sum() > 0:
        print("AVISO: quedan huecos sin rellenar:")
        print(huecos_despues[huecos_despues > 0])

    # 6) Comprobación final: un precio de cierre no puede ser 0 ni negativo.
    if (datos <= 0).any().any():
        raise ValueError("Hay precios menores o iguales a 0: revisa los datos descargados.")

    return datos


# ---------------------------------------------------------------------------
# GUARDADO
# ---------------------------------------------------------------------------

def guardar(precios):
    """Guarda la tabla limpia en data/ como CSV (se abre en Excel o VS Code)."""
    # Creamos la carpeta data/ si no existe (por si alguien clona el repo sin ella).
    CARPETA_DATOS.mkdir(exist_ok=True)
    precios.to_csv(ARCHIVO_SALIDA)  # la fecha se guarda como primera columna
    print(f"Guardado en: {ARCHIVO_SALIDA}")


# ---------------------------------------------------------------------------
# PROGRAMA PRINCIPAL
# ---------------------------------------------------------------------------

def main():
    """Descarga, limpia y guarda los precios, mostrando un resumen por pantalla."""
    print("Periodo pedido:", FECHA_INICIO.date(), "->", ULTIMO_DIA_INCLUIDO.date(), "(ambos incluidos)")

    # 1) Descarga
    cierres = descargar()

    # Fechas que REALMENTE vienen en los datos de cada activo
    # (pueden diferir de las pedidas por fines de semana y festivos).
    print("\nFechas reales descargadas:")
    for ticker in cierres.columns:
        serie = cierres[ticker].dropna()  # dropna() quita los huecos (NaN)
        print(f"  {ticker:8} {serie.index.min().date()} -> {serie.index.max().date()}  ({len(serie)} días)")

    # 2) Limpieza
    print("\nLimpieza:")
    precios = limpiar(cierres)
    print(f"Tabla limpia: {len(precios)} filas, de {precios.index.min().date()} a {precios.index.max().date()}")

    # 3) Guardado
    print()
    guardar(precios)


# Este bloque solo se ejecuta al lanzar el script desde la terminal
# (python src/descargar_precios.py), no al importarlo desde un notebook.
if __name__ == "__main__":
    main()
