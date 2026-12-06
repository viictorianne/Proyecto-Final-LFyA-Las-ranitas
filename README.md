# Proyecto final de la materia LFyA - Las Ranitas
## Integrantes
> García Carrillo Noé <br>
> Guerrero Almonací Emilio Nicolás <br>
> Reyes Alcántara Ángel Gabriel <br>
> Ruiz Evaristo Yamili <br>
> Santos Cruz Lair Abraham <br>
> Vargas Pérez Patricia Victoria <br>
## Tabla de contenidos 
| Apartado | Hecho por |
| --- | --- |
| 1. [Lexer, Parser y Nodos AST](#1-lexer-parser-y-nodos-ast)| - Guerrero Almonací Emilio Nicolás <br> - Santos Cruz Lair Abraham | 
| 2. [Generador de Código TAC](#2-generador-de-código-tac) | - Reyes Alcántara Ángel Gabriel <br> - Vargas Pérez Patricia Victoria |
| 3. [Visualizador AST e Interfaz Flet](#3-visualizador-ast-e-interfaz-flet) | - García Carrillo Noé <br> - Ruiz Evaristo Yamili | 

---
## 1. Lexer, Parser y Nodos AST
### 1.1 Implementación de los Nodos AST (`ast_nodes.py`)
Para implementar los nodos AST construímos una clase base `ASTNode`, con su propio método `children` que devuelve una lista con los nodos hijos del nodo actual.
Para implementar el resto de nodos, analizamos las funciones básicas de los tokens en un compilador, resultando de la siguiente manera:
| Nodo | Función |
| --- | --- |
| `ProgramNode` | Nodo raíz del AST que representa un programa completo. |
| `AssignNode` | Nodo que representa una asignación de variable. |
| `BitOpNode` | Nodo que representa una operación binaria. |
| `IfNode` | Nodo que representa una estructura condicional if-else. |
| `WhileNode` | Nodo que representa un bucle while. |
| `ReadNode` | Nodo que representa una operación de lectura de entrada. |
| `PrintNode` | Nodo que representa una operación de impresión de salida. |
| `ValueNode` | Nodo que representa un valor literal. |
| `VarNode` | Nodo que representa una variable. |
| `DeclNode` | Nodo que representa una declaración tipada. |
| `UnaryOpNode` | Nodo que representa una operación unaria. |

### 1.2 Lexer
Para implementar el Lexer, utilizamos un diccionario `reserved` que contiene las palabras reservadas y una lista `tokens` con los tokens del compilador. después declaramos las expresiones regulares para tokens simples como variables y le indicamos al programa que ignore los espacios y tabulaciones con `t_IGNORE`.
| Expresión | Token | Expresión | Token |
| --- | --- | --- | --- |
| `t_OR` | \|\| | `t_MINUS` | \- |
| `t_AND` | && | `t_TIMES` | \* |
| `t_EQ` | == | `t_DIVIDE` | / |
| `t_NEQ` | != | `t_MOD` | % |
| `t_LE` | <= | `t_ASSIGN` | = |
| `t_GE` | >= | `t_SEMI` | ; |
| `t_LT` | < | `t_LPAREN` | \( |
| `t_GT` | > | `t_RPAREN` | \) |
| `t_NOT` | ! | `t_LBRACE` | \{ |
| `t_PLUS` | \+ | `t_RBRACE` | \} |

También implementamos funciones para aquellos tokens que necesitan procesamiento adicional
| Función | Token |
| --- | --- |
| `t_FLOAT_LIT` | Flotante |
| `t_INT_LIT` | Entero |
| `t_ID` | Identificadores/Palabras reservadas |
| `t_newline` | Salto de línea |
| `t_error` | Error |

Finalmente, tenemos 
| Función | Acción |
| --- | --- |
| `build_lexer` | Construye y devuelve el analizador léxico. |
| `tokenize_code` | Tokeniza el código fuente y devuelve una lista de tokens y errores léxicos. |
---
## 2. Generador de Código TAC

### 2.1 Generador de Instrucciones TAC (`src/backend/tac_generator.py`)
Para traducir el Árbol de Sintaxis Abstracta (AST) a Código de Tres Direcciones lineal, implementamos la clase `TACGenerator` mediante el patrón de diseño **Visitor**. En cada compilación (`generate(root_node)`), se reinician los contadores internos de variables temporales (`t0, t1...`) y etiquetas de salto (`L0, L1...`) para evitar colisiones entre ejecuciones y tolerar árboles nulos o parciales sin lanzar excepciones.

El recorrido diferencia dos categorías de nodos:
* **Nodos de expresión** (`BinOpNode`, `UnaryOpNode`, `ValueNode`, `VarNode`): evalúan subárboles recursivamente respetando la jerarquía de operadores y **retornan la dirección** (literal, identificador o temporal) donde queda almacenado el resultado.
* **Nodos de sentencia** (`ProgramNode`, `DeclNode`, `AssignNode`, `IfNode`, `WhileNode`, `ReadNode`, `PrintNode`): agregan instrucciones lineales a `self.instructions` y controlan el flujo de ejecución mediante saltos condicionales e incondicionales.

| Método / Componente | Responsabilidad en la traducción |
| --- | --- |
| `new_temp()` / `new_label()` | Generan identificadores únicos secuenciales (`t0, t1...` y `L0, L1...`) sin colisiones en bloques anidados. |
| `visit_DeclNode` / `visit_AssignNode` | Emiten asignaciones simples (`x = y`) cuando existe inicialización o asignación de expresiones. |
| `visit_BinOpNode` / `visit_UnaryOpNode` | Traducen operaciones elementales (`t0 = a + b`, `t1 = -x`, `t2 = !flag`) de máximo tres direcciones. |
| `visit_IfNode` | Genera evaluación condicional (`ifFalse cond goto L_else`), bloque `then`, salto `goto L_end` y etiqueta `L_else:`. |
| `visit_WhileNode` | Crea etiqueta de inicio `L_start:`, evalúa condición con `ifFalse cond goto L_end`, recorre el cuerpo y cierra con `goto L_start`. |
| `visit_ReadNode` / `visit_PrintNode` | Traducen las operaciones de entrada y salida estándar (`read id` y `print expr`). |

### 2.2 Exportador de Archivos `.tac` (`src/backend/tac_exporter.py`)
Para persistir el código intermedio generado hacia disco, implementamos la clase `TACExporter` y la función auxiliar `export_tac`:

| Función / Método | Acción |
| --- | --- |
| `TACExporter.export(...)` | Crea el directorio destino `output/tac/` si no existe, normaliza la extensión `.tac` y escribe el archivo en codificación UTF-8. |
| `export_tac(...)` | Punto de entrada simplificado consumido por la interfaz gráfica en `src/ui/app_flet.py` al presionar *Exportar .tac*. |

---
## 3. Visualizador AST e Interfaz Flet

### 3.1 Renderizado Gráfico del AST (`src/ui/ast_visualizer.py`)
Para renderizar el Árbol de Sintaxis Abstracta (AST) de forma visual, implementamos la clase `ASTVisualizer` utilizando la biblioteca **Graphviz**. La clase genera grafos dirigidos formateados como imágenes PNG, aplicando estilos limpios con nodos redondeados y colores institucionales.

| Método / Componente | Responsabilidad en la visualización |
| --- | --- |
| `ASTVisualizer.__init__` | Configura el grafo dirigido (`Digraph(format='png')`) y establece los atributos visuales de los nodos (forma de caja, estilo redondeado, colores y paleta). |
| `render(root_node, filename)` | Punto de entrada que procesa el nodo raíz, invoca el recorrido recursivo y renderiza el archivo final de imagen en disco (limpiando archivos temporales). |
| `_add_node(node)` | Recorre de manera recursiva los atributos de cada nodo (excluyendo líneas) y construye las conexiones (`edge`) y etiquetas descriptivas (`op`, `var_name`, `value`) para inspeccionar la estructura jerárquica. |

### 3.2 Interfaz de Escritorio e Integración (`src/ui/app_flet.py`)
Para orquestar la experiencia de usuario y unificar el pipeline completo del compilador, desarrollamos una interfaz gráfica interactiva de escritorio utilizando **Flet**. 

La aplicación estructura su diseño en un panel izquierdo con un editor de código fuente multilínea (`ft.TextField`) y botones de acción (*Cargar .fi*, *Compilar*, *Exportar .tac*), junto con un panel derecho basado en pestañas (`ft.Tabs`) divididas de la siguiente manera:

| Pestaña de la Interfaz | Componentes y Funcionalidad |
| --- | --- |
| **Pestaña 1 - Flujo Léxico (Tokens)** | Presenta una tabla interactiva (`ft.DataTable`) que desglosa detalladamente el Tipo de Token, el Lexema, la Línea y la Columna calculados por el analizador léxico. |
| **Pestaña 2 - Árbol de Sintaxis Abstracta (PNG)** | Despliega de forma visual la imagen PNG del AST generada por Graphviz mediante el componente `ft.Image`, montada dentro de contenedores con desplazamiento vertical y horizontal (`ft.ScrollMode.ALWAYS`) para inspeccionar árboles profundos o complejos. |
| **Pestaña 3 - Código TAC / Consola de Errores** | Muestra en un área de texto monoespaciada el Código de Tres Direcciones resultante de una compilación exitosa o el listado completo de errores léxicos y sintácticos con sus respectivas coordenadas. |
| **Acción de Exportación** | Conecta el botón *Exportar .tac* con el módulo de exportación para persistir los resultados intermedios en la ruta `output/tac/`. |
| **Validación y Limpieza** | Controla estados vacíos antes de renderizar o exportar y mantiene limpio el directorio de salida `output/ast_images/`. |

---

## 4. Estructura del Proyecto y Ejecución

### 4.1 Organización de directorios
```text
Proyecto-Final-LFyA-Las-ranitas/
├── docs/
│   ├── BITACORA_EQUIPO.md      # Registro de contratos, hitos y pruebas cruzadas
│   └── evidencias/             # Capturas de Flet (valid/factorial, valid/anidados, invalid)
├── output/
│   ├── ast_images/             # Renderizados PNG del AST generados por Graphviz
│   └── tac/                    # Archivos .tac exportados por el compilador
├── src/
│   ├── frontend/               # ast_nodes.py, lexer.py, parser.py, parser.out
│   ├── backend/                # tac_generator.py, tac_exporter.py
│   └── ui/                     # ast_visualizer.py, app_flet.py
└── tests/
    ├── valid/                  # Programas .fi válidos (01_factorial.fi, 02_anidados_logica.fi)
    └── invalid/                # Casos .fi con errores léxicos y sintácticos
```

### 4.2 Requisitos e inicio rápido
1. Instalar los binarios del sistema de **Graphviz** y agregarlos al `PATH`.
2. Instalar las dependencias de Python compatibles con el entorno de escritorio:
   ```bash
   pip install ply flet==0.28.3 fastapi==0.115.12 graphviz
   ```
3. Ejecutar la aplicación desde la raíz del repositorio:
   ```bash
   python src/ui/app_flet.py
   ```