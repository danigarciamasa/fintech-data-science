# CLAUDE.md

## Qué es este proyecto

Portfolio educativo de 18 retos de data science con datos reales de finanzas y tecnología (bolsa, criptomonedas, préstamos, fraude, clientes de banca). Cada reto responde a una pregunta concreta (ver la lista en `README.md`) y los resultados se publican aunque la respuesta sea negativa. Es material educativo: nada debe presentarse como consejo de inversión.

El proyecto está en su fase inicial (reto 2 de 18): de momento solo existe la estructura de carpetas, sin código, dependencias declaradas ni tests. Cuando se añadan (p. ej. `requirements.txt`, scripts en `src/`), actualiza este archivo con los comandos reales.

## Idioma

Todo el proyecto está en español: README, nombres de ramas (`leccion-2-radar`, `actualiza-readme`), mensajes de commit y comentarios. Mantén el español en el código, notebooks, commits y PRs.

## Estructura y convenciones

- `data/`: datos descargados. Está en `.gitignore` (solo se versiona `data/.gitkeep`); los datos deben poder regenerarse con scripts de `src/`, así que cualquier descarga debe ir acompañada de su script.
- `notebooks/`: análisis exploratorios y resultados en Jupyter.
- `src/`: código Python reutilizable (descarga, limpieza, funciones) que importan los notebooks.
- `models/`: modelos entrenados.
- Las claves de API van en `.env` (ignorado por git), nunca en el código ni en notebooks.

## Stack previsto

Python (pandas, NumPy, scikit-learn), SQL con DuckDB, PySpark, PyTorch.

## Flujo de Git

Se trabaja en ramas y se integra en `main` mediante pull requests en GitHub (no se hace commit directo a `main`).

## Cómo trabajar conmigo

- Mi nivel: soy estudiante de Business Analytics y estoy aprendiendo. Python medio/bajo, SQL bajo, Git medio/bajo. Explícame las cosas en lenguaje sencillo y define los términos técnicos la primera vez que salgan.
- Mi entorno: Windows con VS Code y terminal PowerShell. Dame siempre comandos de PowerShell, no de Mac o Linux.
- Antes de escribir código: cuéntame primero el plan en pocos pasos y espera a que te diga que sí.
- Cuando escribas código: pasos pequeños, pocas líneas cada vez y comentarios en español que expliquen qué hace cada parte. Si hay varias formas de hacerlo, dime cuál eliges y por qué.
- Git: no hagas commits ni push sin que yo te lo pida. Los commits los hago yo.
- Costes: no uses nada de pago (API de Claude, servicios de cloud) sin avisarme antes.
- Seguridad: nunca escribas claves en el código; van en `.env`. Avísame si ves algún dato o clave a punto de subirse a GitHub.
- Bolsa y cripto: recuerda en las conclusiones que nada de esto es consejo de inversión.