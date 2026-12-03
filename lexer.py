'''
Implementa el analizador léxico y tokenización 
'''
from ply.lex import lex

# Diccionario de palabras reservadas
reserved = {
    'int': 'TYPE_INT',
    'float': 'TYPE_FLOAT',
    'bool': 'TYPE_BOOL',
    'true': 'TRUE',
    'false': 'FALSE',
    'if': 'IF',
    'else': 'ELSE',
    'while': 'WHILE',
    'read': 'READ',
    'print': 'PRINT',
}

# Lista de tokens
tokens = [
    'ID',
    'FLOAT_LIT',
    'INT_LIT',
    # Operadores Lógicos
    'OR', 'AND', 'NOT',
    # Operadores Relacionales
    'EQ', 'NEQ', 'LT', 'LE', 'GT', 'GE',
    # Operadores aritméticos
    'PLUS', 'MINUS', 'TIMES', 'DIVIDE', 'MOD',
    # Asignación y delimitadores
    'ASSIGN', 'SEMI',
    'LPAREN', 'RPAREN',
    'LBRACE', 'RBRACE',
] + list(reserved.values())

# Expresiones regulares para tokens simples
t_OR      = r'\|\|'
t_AND     = r'&&'
t_EQ      = r'=='
t_NEQ     = r'!='
t_LE      = r'<='
t_GE      = r'>='
t_LT      = r'<'
t_GT      = r'>'
t_NOT     = r'!'
t_PLUS    = r'\+'
t_MINUS   = r'-'
t_TIMES   = r'\*'
t_DIVIDE  = r'/'
t_MOD     = r'%'
t_ASSIGN  = r'='
t_SEMI    = r';'
t_LPAREN  = r'\('
t_RPAREN  = r'\)'
t_LBRACE  = r'\{'
t_RBRACE  = r'\}'

t_ignore = ' \t'  # Ignorar espacios y tabulaciones

lexer_errors = [] # Lista para almacenar errores léxicos

def find_column(input_text, token):
    '''Calcula la columna desde el último salto de línea.'''
    last_cr = input_text.rfind('\n', 0, token.lexpos)
    if last_cr < 0:
        last_cr = -1
    return token.lexpos - last_cr

def t_COMMENT(t):
    r'//.*'
    pass # Ignorar comentarios

'''Funciones para tokens con procesamiento adicional'''

def t_FLOAT_LIT(t):
    r'\d+\.\d+'
    t.value = float(t.value)
    return t

def t_INT_LIT(t):
    r'\d+'
    t.value = int(t.value)
    return t

def t_ID(t):
    r'[a-zA-Z_][a-zA-Z0-9_]*'
    t.type = reserved.get(t.value, 'ID')
    return t

def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

def t_error(t):
    col = find_column(t.lexer.lexdata, t)
    lexer_errors.append(
        f"[Error Léxico] Carácter ilegal '{t.value[0]}' en línea {t.lineno}, columna {col}"
    )
    t.lexer.skip(1)

def build_lexer():
    '''Construye y devuelve el analizador léxico.'''
    return lex()

def tokenize_code(code):
    '''Tokeniza el código fuente y devuelve una lista de tokens y errores léxicos.'''
    global lexer_errors
    lexer_errors = []
    lexer = build_lexer()
    lexer.input(code)

    token_list = []
    while True:
        tok = lexer.token()
        if not tok:
            break
        token_list.append({
            'type': tok.type,
            'lexeme': str(tok.value),
            'lineno': tok.lineno,
            'column': find_column(code, tok)
        })
    return token_list, list(lexer_errors)