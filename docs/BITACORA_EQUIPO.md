# Bitácora del equipo

## Pareja 3: integración y pruebas
- Interfaz y visualizador integrados con el lexer, parser y generador TAC.
- Probados en escritorio: Cargar .fi, Compilar y Exportar .tac.
- Pruebas: 01_factorial, 02_anidados_logica, 01_error_sintaxis y 02_error_lexico.
- Evidencia en docs/evidencias/.
- Bloqueo: en modo web, Flet 0.28.3 fallaba con FastAPI 0.165.1.
- Solución: instalar fastapi==0.115.12.