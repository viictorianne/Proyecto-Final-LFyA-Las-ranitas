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

---
## 3. Visualizador AST e Interfaz Flet
