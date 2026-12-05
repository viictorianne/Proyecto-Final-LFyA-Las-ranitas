'''
Implementación de nodos necesarios para cubrir la especificación completa del proyecto
'''

class ASTNode:
    '''Clase base para todos los nodos del AST.'''
    def __init__(self, lineno=0):
        self.lineno = lineno
    def children(self):
        ''' Devuelve una lista con los nodos hijos del nodo actual.'''
        res = []
        for attr, val in vars(self).items():
            if attr == 'lineno':
                continue
            if isinstance(val, list):
                res.extend([item for item in val if isinstance(item, ASTNode)])
            elif isinstance(val, ASTNode):
                res.append(val)
        return res

class ProgramNode(ASTNode):
    '''Nodo raíz del AST que representa un programa completo.'''
    def __init__(self, statements):
        super().__init__(1)
        self.statements = statements

class AssignNode(ASTNode):
    '''Nodo que representa una asignación de variable.'''
    def __init__(self, var_name, expr, lineno=0):
        super().__init__(lineno)
        self.var_name = var_name
        self.expr = expr

class BinOpNode(ASTNode):
    '''Nodo que representa una operación binaria.'''
    def __init__(self, op, left, right, lineno=0):
        super().__init__(lineno)
        self.op = op
        self.left = left
        self.right = right

class IfNode(ASTNode):
    '''Nodo que representa una estructura condicional if-else.'''
    def __init__(self, cond, then_body, else_body=None, lineno=0):
        super().__init__(lineno)
        self.cond = cond
        self.then_body = then_body
        self.else_body = else_body

class WhileNode(ASTNode):
    '''Nodo que representa un bucle while.'''
    def __init__(self, cond, body, lineno=0):
        super().__init__(lineno)
        self.cond = cond
        self.body = body

class ReadNode(ASTNode):
    '''Nodo que representa una operación de lectura de entrada.'''
    def __init__(self, var_name, lineno=0):
        super().__init__(lineno)
        self.var_name = var_name

class PrintNode(ASTNode):
    '''Nodo que representa una operación de impresión de salida.'''
    def __init__(self, expr, lineno=0):
        super().__init__(lineno)
        self.expr = expr

class ValueNode(ASTNode):
    '''Nodo que representa un valor literal (int, float, string, bool, etc.)'''
    def __init__(self, value, lineno=0):
        super().__init__(lineno)
        self.value = value

class VarNode(ASTNode):
    '''Nodo que representa una variable.'''
    def __init__(self, var_name, lineno=0):
        super().__init__(lineno)
        self.var_name = var_name

class DeclNode(ASTNode):
    '''Nodo que representa una declaración tipada (ej. int x = 10; o float y;)'''
    def __init__(self, var_type, var_name, expr=None, lineno=0):
        super().__init__(lineno)
        self.var_type = var_type
        self.var_name = var_name
        self.expr = expr

class UnaryOpNode(ASTNode):
    '''Nodo que representa una operación unaria (-x, !flag)'''
    def __init__(self, op, operand, lineno=0):
        super().__init__(lineno)
        self.op = op
        self.operand = operand