'''
Analizador sintáctico LALR(1) con PLY para FI-Lang.
Valida la estructura gramatical de los tokens y construye el Árbol de Sintaxis
Abstracta (AST) utilizando las clases definidas en ast_nodes.py.
'''
from ply.yacc import yacc
import lexer as lexer_module
from lexer import tokens, build_lexer, find_column
from ast_nodes import (
    ProgramNode,
    AssignNode,
    BinOpNode,
    IfNode,
    WhileNode,
    ReadNode,
    PrintNode,
    ValueNode,
    VarNode,
    DeclNode,
    UnaryOpNode,
)

syntax_errors = []

# IFX y ELSE resuelven el conflicto Shift/Reduce del "dangling else".
precedence = (
    ('nonassoc', 'IFX'),
    ('nonassoc', 'ELSE'),
    ('left', 'OR'),
    ('left', 'AND'),
    ('nonassoc', 'EQ', 'NEQ', 'LT', 'LE', 'GT', 'GE'),
    ('left', 'PLUS', 'MINUS'),
    ('left', 'TIMES', 'DIVIDE', 'MOD'),
    ('right', 'UMINUS', 'NOT'),
)

def p_program(p):
    '''program : stmt_list'''
    p[0] = ProgramNode(p[1])


def p_stmt_list_multiple(p):
    '''stmt_list : stmt_list stmt'''
    p[0] = p[1] + [p[2]]


def p_stmt_list_empty(p):
    '''stmt_list : empty'''
    p[0] = []


def p_empty(p):
    '''empty :'''
    pass


def p_block(p):
    '''block : LBRACE stmt_list RBRACE'''
    p[0] = p[2]


def p_type_spec(p):
    '''type_spec : TYPE_INT
                 | TYPE_FLOAT
                 | TYPE_BOOL'''
    p[0] = p[1]

def p_stmt_decl_init(p):
    '''stmt : type_spec ID ASSIGN expr SEMI'''
    p[0] = DeclNode(p[1], p[2], expr=p[4], lineno=p.lineno(2))


def p_stmt_decl(p):
    '''stmt : type_spec ID SEMI'''
    p[0] = DeclNode(p[1], p[2], expr=None, lineno=p.lineno(2))


def p_stmt_assign(p):
    '''stmt : ID ASSIGN expr SEMI'''
    p[0] = AssignNode(p[1], p[3], lineno=p.lineno(1))


def p_stmt_if(p):
    '''stmt : IF LPAREN expr RPAREN block %prec IFX'''
    p[0] = IfNode(p[3], p[5], else_body=None, lineno=p.lineno(1))


def p_stmt_if_else(p):
    '''stmt : IF LPAREN expr RPAREN block ELSE block'''
    p[0] = IfNode(p[3], p[5], else_body=p[7], lineno=p.lineno(1))


def p_stmt_while(p):
    '''stmt : WHILE LPAREN expr RPAREN block'''
    p[0] = WhileNode(p[3], p[5], lineno=p.lineno(1))


def p_stmt_read(p):
    '''stmt : READ LPAREN ID RPAREN SEMI'''
    p[0] = ReadNode(p[3], lineno=p.lineno(1))


def p_stmt_print(p):
    '''stmt : PRINT LPAREN expr RPAREN SEMI'''
    p[0] = PrintNode(p[3], lineno=p.lineno(1))

def p_expr_binop(p):
    '''expr : expr OR expr
            | expr AND expr
            | expr EQ expr
            | expr NEQ expr
            | expr LT expr
            | expr LE expr
            | expr GT expr
            | expr GE expr
            | expr PLUS expr
            | expr MINUS expr
            | expr TIMES expr
            | expr DIVIDE expr
            | expr MOD expr'''
    p[0] = BinOpNode(p[2], p[1], p[3], lineno=p.lineno(2))


def p_expr_uminus(p):
    '''expr : MINUS expr %prec UMINUS'''
    p[0] = UnaryOpNode(p[1], p[2], lineno=p.lineno(1))


def p_expr_not(p):
    '''expr : NOT expr'''
    p[0] = UnaryOpNode(p[1], p[2], lineno=p.lineno(1))


def p_expr_group(p):
    '''expr : LPAREN expr RPAREN'''
    p[0] = p[2]


def p_expr_int(p):
    '''expr : INT_LIT'''
    p[0] = ValueNode(p[1], lineno=p.lineno(1))


def p_expr_float(p):
    '''expr : FLOAT_LIT'''
    p[0] = ValueNode(p[1], lineno=p.lineno(1))


def p_expr_true(p):
    '''expr : TRUE'''
    p[0] = ValueNode(True, lineno=p.lineno(1))


def p_expr_false(p):
    '''expr : FALSE'''
    p[0] = ValueNode(False, lineno=p.lineno(1))


def p_expr_id(p):
    '''expr : ID'''
    p[0] = VarNode(p[1], lineno=p.lineno(1))

def p_error(p):
    if p is None:
        syntax_errors.append("[Error Sintáctico] Fin de archivo inesperado (EOF).")
        return
    col = find_column(p.lexer.lexdata, p) if getattr(p, "lexer", None) else 0
    syntax_errors.append(
        f"[Error Sintáctico] Token inesperado '{p.value}' ({p.type}) en línea {p.lineno}, columna {col}"
    )


def build_parser(debug=True, outputdir="."):
    '''Construye la tabla LALR(1) y genera el archivo de diagnóstico parser.out.'''
    return yacc(debug=debug, outputdir=outputdir, tabmodule="parsetab")


def parse_code(code, debug=True, outputdir="."):
    '''
    Ejecuta el análisis léxico y sintáctico sobre el código fuente.
    Retorna una tupla (ast, errors) lista para ser consumida por Flet y TACGenerator.
    '''
    global syntax_errors
    syntax_errors = []
    lexer_module.lexer_errors.clear()

    lexer = build_lexer()
    parser = build_parser(debug=debug, outputdir=outputdir)
    ast = parser.parse(code, lexer=lexer)

    all_errors = list(lexer_module.lexer_errors) + list(syntax_errors)
    return ast, all_errors