# Registro de errores de Claude Code

Durante el proyecto llevo un registro de los errores que comete Claude Code y cómo los detecto y corrijo. La IA acelera el trabajo, pero la revisión es responsabilidad mía.

| # | Qué le pedí | Qué hizo mal | Cómo lo detecté | Cómo lo corregí |
|---|---|---|---|---|
| 1 | `/init` para que generara el CLAUDE.md leyendo el repo | Puso que el proyecto estaba en el "reto 1 de 18" (estoy en el 2): supuso que era el 1 porque aún no había código. También hizo una línea en inglés aunque el proyecto es en español | Leyendo el archivo entero antes de darlo por bueno | Lo corregí a mano y añadí la sección "Cómo trabajar conmigo" con mi nivel, mi entorno y mis normas, que la IA no podía adivinar |
| 2 | Un plan para el script de descarga de precios, antes de escribir código | Se contradecía: decía que fijaba las fechas para que el script fuera reproducible, pero la fecha final era "ayer", que cambia cada día | Leyendo el plan con calma antes de aprobarlo (modo plan) | Le pedí que no lo llamara reproducible y que el script muestre por pantalla las fechas que usa |
| 3 | La función que descarga los precios con yfinance | La descarga le falló al ejecutarla él y le echó la culpa a mi antivirus (Avast). Me propuso cambiar su configuración, quitando una protección, sin haberlo comprobado | Ejecuté yo el script en mi terminal y descargó todo bien sin tocar Avast | No cambié el antivirus. Aprendí a verificar sus diagnósticos antes de tocar nada en mi ordenador |