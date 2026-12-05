class TACGenerator:
    """Generador de Código de Tres Direcciones (TAC) mediante patrón Visitor."""

    def __init__(self):
        self.instructions = []
        self.temp_count = 0
        self.label_count = 0

    def new_temp(self) -> str:
        temp = f"t{self.temp_count}"
        self.temp_count += 1
        return temp

    def new_label(self) -> str:
        label = f"L{self.label_count}"
        self.label_count += 1
        return label

    def generate(self, root_node) -> str:
        """Recibe la raíz del AST (ProgramNode) y devuelve el código TAC en texto."""
        self.instructions = []
        self.temp_count = 0
        self.label_count = 0
        self.visit(root_node)
        return "\n".join(self.instructions)

    def visit(self, node):
        if node is None:
            return None
        method_name = f"visit_{type(node).__name__}"
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        return None

    def _visit_block(self, block):
        if not block:
            return
        for stmt in block:
            self.visit(stmt)

    # --- Sentencias y Estructuras de Control ---

    def visit_ProgramNode(self, node):
        self._visit_block(node.statements)

    def visit_DeclNode(self, node):
        if node.expr is not None: 
            val_addr = self.visit(node.expr)
            if val_addr is not None:
                self.instructions.append(f"    {node.var_name} = {val_addr}")

    def visit_AssignNode(self, node):
        val_addr = self.visit(node.expr)
        if val_addr is not None:
            self.instructions.append(f"    {node.var_name} = {val_addr}")

    def visit_IfNode(self, node):
        cond_addr = self.visit(node.cond)
        if cond_addr is None:
            return

        if node.else_body:
            l_else = self.new_label()
            l_end = self.new_label()
            self.instructions.append(f"    ifFalse {cond_addr} goto {l_else}")
            self._visit_block(node.then_body)
            self.instructions.append(f"    goto {l_end}")
            self.instructions.append(f"{l_else}:")
            self._visit_block(node.else_body)
            self.instructions.append(f"{l_end}:")
        else:
            l_end = self.new_label()
            self.instructions.append(f"    ifFalse {cond_addr} goto {l_end}")
            self._visit_block(node.then_body)
            self.instructions.append(f"{l_end}:")

    def visit_WhileNode(self, node):
        l_start = self.new_label()
        l_end = self.new_label()
        self.instructions.append(f"{l_start}:")
        cond_addr = self.visit(node.cond)
        if cond_addr is None:
            return
        self.instructions.append(f"    ifFalse {cond_addr} goto {l_end}")
        self._visit_block(node.body)
        self.instructions.append(f"    goto {l_start}")
        self.instructions.append(f"{l_end}:")

    def visit_ReadNode(self, node):
        self.instructions.append(f"    read {node.var_name}")

    def visit_PrintNode(self, node):
        val_addr = self.visit(node.expr)
        if val_addr is not None:
            self.instructions.append(f"    print {val_addr}")

    # --- Expresiones (retornan dirección: literal, variable o temporal) ---

    def visit_BinOpNode(self, node):
        l_addr = self.visit(node.left)
        r_addr = self.visit(node.right)
        if l_addr is None or r_addr is None:
            return None
        t = self.new_temp()
        self.instructions.append(f"    {t} = {l_addr} {node.op} {r_addr}")
        return t

    def visit_UnaryOpNode(self, node):
        val_addr = self.visit(node.operand)
        if val_addr is None:
            return None
        t = self.new_temp()
        self.instructions.append(f"    {t} = {node.op}{val_addr}")
        return t

    def visit_ValueNode(self, node):
        if isinstance(node.value, bool):
            return "true" if node.value else "false"
        return str(node.value)

    def visit_VarNode(self, node):
        return node.var_name