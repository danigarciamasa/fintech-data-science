# Fintech Data Science

18 retos de data science con datos reales de finanzas y tecnología: bolsa, criptomonedas, préstamos, fraude y clientes de banca. Cada reto responde a una pregunta concreta con Python, SQL, machine learning o IA, y publico los resultados aunque la respuesta sea "esto no funciona".

## Preguntas que este proyecto va a responder

- ¿Cuál ha sido la mejor inversión de la última década: big tech, empresas españolas como Inditex o Santander, Bitcoin o el S&P 500?
- ¿Para qué pide dinero la gente y quién no devuelve sus préstamos?
- ¿Cómo debería invertir un estudiante que ahorra 50 € al mes?
- ¿Son ciertos los mitos de la bolsa, como el "efecto lunes"?
- ¿Puede un modelo detectar fraudes con tarjeta, y cuánto dinero ahorraría?
- ¿Qué tipos de cliente tiene un banco, según un algoritmo?
- ¿Se puede predecir el precio de una acción o de Bitcoin?
- ¿Qué riesgos preocupan a las big tech, según sus informes anuales?
- ¿Puede una IA responder preguntas sobre la bolsa hechas en español?
- ¿Puedo tener un robot en la nube que recoja datos de bolsa cada día gratis?

## Estructura del repositorio

- `data/`: datos descargados (no se suben a GitHub; se pueden volver a descargar con los scripts).
- `notebooks/`: análisis exploratorios y resultados, en Jupyter.
- `src/`: código reutilizable en Python (descarga y limpieza de datos, funciones).
- `models/`: modelos entrenados.
- `figuras/`: gráficos con los resultados.

## Herramientas

Python (pandas, NumPy, scikit-learn), SQL (DuckDB), PySpark, PyTorch, Git y GitHub, Claude y Claude Code.

## Estado

🚧 En progreso: reto 2 de 18.

## Retos

### Reto 2: radar de big tech con Claude Code

**Pregunta:** ¿qué gran tecnológica ha sido la mejor y la peor del último mes?

**Qué hice:** programé con Claude Code dos scripts en Python. `src/descargar_precios.py` descarga 10 años de precios (Apple, Microsoft, NVIDIA, Google, Amazon, Meta, Tesla, Bitcoin y el S&P 500) con yfinance y los limpia. `src/radar_big_tech.py` calcula la rentabilidad del último mes y dibuja el radar.

**Resultado (del 04/11/2026 al 04/12/2026):** solo Tesla subió (+6,6 %). El mercado (S&P 500) cayó un 5,1 %, NVIDIA un 30,5 % y Bitcoin un 43,6 %.

![Radar de big tech](figuras/radar_big_tech.png)

**Trabajar con una IA:** revisé cada paso y anoté 4 errores de Claude Code en [registro-errores-claude.md](registro-errores-claude.md). El más importante: me dio una explicación convincente de un fallo (culpó al antivirus) que no había comprobado.

**Cómo ejecutarlo:** ver la sección "Comandos" de [CLAUDE.md](CLAUDE.md).

## Aviso

Este proyecto es educativo. Nada de lo que contiene es consejo de inversión.