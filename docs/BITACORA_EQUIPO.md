# Bitácora 

**Asignatura:** Lenguajes Formales y Autómatas (0442) — UNAM Facultad de Ingeniería  
**Proyecto:** Compilador Front-End FI-Lang y Generador de Código TAC  
**Repositorio:** `viictorianne/Proyecto-Final-LFyA-Las-ranitas`  
**Fecha y ventana de ejecución:** 02/12/2026 a 06/12/2026

---

## 1. Organización del Equipo y Ramas Git

| Pareja | Integrantes | Rama Asignada | Módulos Responsables |
| :--- | :--- | :--- | :--- |
| **Pareja 1** | Guerrero Almonací Emilio Nicolás / Santos Cruz Lair Abraham | `feat/lexer-parser` | `ast_nodes.py`, `lexer.py`, `parser.py`, `parser.out` |
| **Pareja 2** | Reyes Alcántara Ángel Gabriel / Vargas Pérez Patricia Victoria | `feat/tac-generator` | `tac_generator.py`, `tac_exporter.py`, pruebas `.fi` |
| **Pareja 3** | García Carrillo Noé / Ruiz Evaristo Yamili | `feat/flet-visualizer` | `ast_visualizer.py`, `app_flet.py`, capturas AST |

---

## 2. Contratos de Interfaz Acordados

1. **Contrato AST (`ast_nodes.py` — Pareja 1 → Parejas 2 y 3):**
   * Todos los nodos heredan de `ASTNode`, exponen `self.lineno` y definen el método `children()` para que `ASTVisualizer` recorra el árbol genéricamente al construir el grafo PNG.
   * Clases concretas definidas (12 clases totales contando `ASTNode`): `ProgramNode`, `DeclNode`, `AssignNode`, `BinOpNode`, `UnaryOpNode`, `IfNode`, `WhileNode`, `ReadNode`, `PrintNode`, `ValueNode`, `VarNode`.
   * Convención de atributos: `var_name` (identificadores), `op` (operadores), `value` (literales), `statements` / `then_body` / `else_body` / `body` como listas de Python (`list`). En `DeclNode`, `expr=None` indica declaración sin inicialización (`float y;`).

2. **Contrato Front-End (`lexer.py` y `parser.py` — Pareja 1 → Parejas 2 y 3):**
   * `tokenize_code(source_text)` retorna la lista de tokens con tipo, lexema, línea y columna, además de los errores léxicos detectados.
   * `parse_code(source_text, debug=False)` retorna la tupla `(ast, errors)` donde `ast` es una instancia de `ProgramNode` (o `None` si falla el análisis) y `errors` es una lista de mensajes formateados con línea y columna.

3. **Contrato Back-End y Visualización (Parejas 2 y 3):**
   * `TACGenerator().generate(ast) -> str` devuelve el código TAC lineal con temporales (`t0, t1...`) y etiquetas (`L0, L1...`); si `ast is None`, retorna cadena vacía sin lanzar excepción.
   * `export_tac(tac_code, filename, output_dir="output/tac") -> str` normaliza la extensión `.tac` y guarda el archivo en `output/tac/`.
   * `ASTVisualizer().render(ast, filename) -> str` exporta la imagen `.png` mediante Graphviz con marca de tiempo para evitar problemas de caché en Flet.

---

## 3. Registro de Hitos Horarios, Bloqueos y Resoluciones

### Hito 1 — Contrato AST y Léxico
* **Estado:** Completado y fusionado en `main` mediante Pull Request revisado de forma cruzada.
* **Commits y avances realizados por Pareja 1:**
  1. Definición de la jerarquía de 12 clases en `src/frontend/ast_nodes.py` con el método auxiliar `children()`.
  2. Implementación de `src/frontend/lexer.py` con palabras reservadas (`reserved`), conteo de línea/columna y manejo de errores léxicos (`t_error`).
* **Acuerdos y bloqueos:**
  * *Bloqueo:* Se requería uniformar los nombres de nodos para literales, E/S y declaraciones sin valor inicial para que el *Visitor* de la Pareja 2 y el renderizador de la Pareja 3 operaran sin ambigüedad.
  * *Resolución:* Se acordó estandarizar `ValueNode`, `VarNode`, `ReadNode`, `PrintNode`, `UnaryOpNode` y `DeclNode(..., expr=None)`, evitando emitir instrucciones TAC innecesarias en declaraciones sin asignación inicial.

### Hito 2 — Parser LALR(1), Generador TAC y Visualizador Graphviz
* **Estado:** Completado y fusionado en `main` (PR #4 aprobado por `lrs5cz` para `feat/tac-generator`, y PRs cruzados para `feat/lexer-parser` y `feat/flet-visualizer`).
* **Commits y avances por pareja:**
  * **Pareja 1:** Implementación de reglas BNF en `src/frontend/parser.py` con precedencia explícita y resolución del *dangling else* (`IFX`), generando `parser.out` limpio.
  * **Pareja 2:** Implementación del patrón *Visitor* en `src/backend/tac_generator.py` y del exportador `src/backend/tac_exporter.py` hacia `output/tac/`.
  * **Pareja 3:** Implementación de `src/ui/ast_visualizer.py` para renderizar nodos AST a imágenes `.png` con Graphviz.
* **Acuerdos y bloqueos:**
  * *Bloqueo:* Si la aplicación gráfica se ejecuta desde `src/ui/` en lugar de la raíz del repositorio, las rutas relativas podían crear carpetas `output/tac/` duplicadas.
  * *Resolución:* `TACExporter` crea automáticamente la ruta destino con `pathlib.Path` y recibe la ruta anclada a la raíz del proyecto desde `app_flet.py`.

### Hito 3 — Integración End-to-End en Flet
* **Estado:** Integrado y verificado en aplicación de escritorio (`src/ui/app_flet.py`).
* **Avances de integración (Parejas 2 y 3):**
  * Conexión del pipeline completo en los botones **Cargar .fi**, **Compilar** y **Exportar .tac**, desplegando las 3 pestañas requeridas (*1. Tokens*, *2. AST Gráfico (PNG)* y *3. Código TAC / Errores*).
* **Acuerdos y bloqueos:**
  * *Bloqueo:* Al ejecutar la interfaz en modo web, `Flet 0.28.3` presentaba fallos de compatibilidad con `FastAPI 0.165.1`.
  * *Resolución:* Se fijó la versión compatible instalando `fastapi==0.115.12` y se validó la ejecución fluida de la interfaz en modo escritorio.

### Hito 4 — Pruebas Cruzadas y Release Final
* **Estado:** Completado con evidencias respaldadas en `docs/evidencias/` y listo para etiquetado `v1.0-entrega`.
* **Actividades de cierre:**
  * Ejecución de la batería `.fi` (casos válidos e inválidos) desde consola y desde la interfaz Flet.
  * Respaldo de capturas de pantalla en `docs/evidencias/`, exportación del historial `git log --stat --graph` y actualización final de `README.md` y `BITACORA_EQUIPO.md`.

---

## 4. Pruebas Cruzadas de Caja Negra (Batería `.fi`)

| Archivo de Prueba | Tipo de Caso | Resultado Esperado | Resultado Observado (TAC y Flet) |
| :--- | :--- | :--- | :--- |
| `tests/valid/01_factorial.fi` | Ciclo `while` y multiplicación | Sin errores; generación de etiquetas `L0`/`L1`, temporales `t0`–`t2` y exportación `.tac`. | **Exitoso:** `Errores: []`, AST renderizado en PNG y `01_factorial.tac` exportado en `output/tac/`. |
| `tests/valid/02_anidados_logica.fi` | Precedencia (`*`, `+`, `&&`, `!`, `-`) e `if-else` dentro de `while` | Sin errores; evaluación previa de unarios y multiplicación, etiquetas `L0`–`L3` y temporales `t0`–`t8` sin colisiones. | **Exitoso:** `Errores: []`, árbol completo en Flet y `02_anidados_logica.tac` exportado en `output/tac/`. |
| `tests/invalid/01_error_sintaxis.fi` | Declaración incompleta (`int x = ;`) | Reporte de error sintáctico con línea/columna; `TACGenerator` no colapsa y bloquea exportación `.tac`. | **Exitoso:** Detectado `[Error Sintáctico] Token inesperado ';'` en línea 1, columna 9; sin `Traceback` ni exportación `.tac`. |
| `tests/invalid/02_error_lexico.fi` | Carácter ilegal (`@`) en expresión | Reporte de error léxico con línea/columna; tolerancia a fallo sin colapso en Flet ni en el generador TAC. | **Exitoso:** Detectado `[Error Léxico] Carácter ilegal '@'` en línea 1, columna 16; sin `Traceback` ni exportación `.tac`. |