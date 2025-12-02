"""
Disciplina: Compiladores.
Professor: Maurício Rodrigues Lima.
Linguagem: Python.
Nome da Linguagem Desenvolvida: ASI.
Alunos: Carlos Eduardo,
        Diony Tarso Ferreira Filho,
        Gabriel Jonas Lucio,
        Manel,
        Sergio Filho.
"""


# asm_generator.py
# ------------------------------
# Gerador MIPS - VERSÃO FINAL (Com correção de bugs)
# ------------------------------

class MIPSGenerator:
    def __init__(self):
        self.data_section = []
        self.text_section = []
        self.label_count = 0
        self.vars_offset = {}
        self.stack_size = 0

    def generate(self, ast):
        self.emit_text(".text")
        self.emit_text(".globl main")
        self.visit(ast)
        return "\n".join(self.data_section + self.text_section)

    def emit_text(self, line):
        self.text_section.append(line)

    def new_label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def visit(self, node):
        return getattr(self, f'visit_{type(node).__name__}')(node)

    def visit_Programa(self, node):
        funcs = [d for d in node.declaracoes if type(d).__name__ == 'FuncaoDecl']
        stmts = [d for d in node.declaracoes if type(d).__name__ != 'FuncaoDecl']
        for f in funcs: self.visit(f)
        if stmts:
            self.emit_text("\nmain:")
            self.emit_text("  move $fp, $sp")
            for s in stmts: self.visit(s)
            self.emit_text("  li $v0, 10")
            self.emit_text("  syscall")

    def visit_FuncaoDecl(self, node):
        self.emit_text(f"\n{node.nome}:")
        self.emit_text("  sw $fp, -4($sp)")
        self.emit_text("  sw $ra, -8($sp)")
        self.emit_text("  move $fp, $sp")
        self.emit_text("  addiu $sp, $sp, -12")
        self.vars_offset = {}
        self.stack_size = 12
        offset_param = 4
        for p_name, _ in node.params:
            self.vars_offset[p_name] = offset_param
            offset_param += 4
        for stmt in node.corpo: self.visit(stmt)
        self.emit_text("  move $sp, $fp")
        self.emit_text("  lw $ra, -8($sp)")
        self.emit_text("  lw $fp, -4($sp)")
        self.emit_text("  jr $ra")

    def visit_VarDecl(self, node):
        self.stack_size += 4
        self.emit_text("  addiu $sp, $sp, -4")
        self.vars_offset[node.nome] = -self.stack_size
        if node.valor:
            self.visit(node.valor)
            off = self.vars_offset[node.nome]
            self.emit_text(f"  sw $t0, {off}($fp)")

    def visit_Atribuicao(self, node):
        self.visit(node.valor)
        off = self.vars_offset[node.nome]
        self.emit_text(f"  sw $t0, {off}($fp)")

    # --- CORREÇÃO DO ERRO DO USUÁRIO ---
    def visit_Literal(self, node):
        val = node.valor
        # Truque para não quebrar com decimais/bools no MIPS básico
        if node.tipo == 'decimal':
            val = int(val)
        elif node.tipo == 'booleano':
            val = 1 if val == 'verdadeiro' else 0
        elif node.tipo == 'caractere':
            val = ord(val) if isinstance(val, str) else val

        self.emit_text(f"  li $t0, {val}")

    # -----------------------------------

    def visit_VarUso(self, node):
        off = self.vars_offset[node.nome]
        self.emit_text(f"  lw $t0, {off}($fp)")

    def visit_BinOp(self, node):
        self.visit(node.esq)
        self.emit_text("  subu $sp, $sp, 4")
        self.emit_text("  sw $t0, ($sp)")
        self.visit(node.dir)
        self.emit_text("  lw $t1, ($sp)")
        self.emit_text("  addu $sp, $sp, 4")
        ops = {'+': 'add', '-': 'sub', '*': 'mul', '/': 'div', '<': 'slt', '>': 'sgt', '==': 'seq'}
        if node.op in ops:
            self.emit_text(f"  {ops[node.op]} $t0, $t1, $t0")

    def visit_ChamadaFunc(self, node):
        if node.nome == 'escreva':
            self.visit(node.args[0])
            self.emit_text("  move $a0, $t0")
            self.emit_text("  li $v0, 1")
            self.emit_text("  syscall")
            self.emit_text("  li $a0, 10")  # Newline
            self.emit_text("  li $v0, 11")
            self.emit_text("  syscall")
        else:
            for arg in reversed(node.args):
                self.visit(arg)
                self.emit_text("  subu $sp, $sp, 4")
                self.emit_text("  sw $t0, ($sp)")
            self.emit_text(f"  jal {node.nome}")
            n_args = len(node.args) * 4
            if n_args > 0: self.emit_text(f"  addiu $sp, $sp, {n_args}")
            self.emit_text("  move $t0, $v0")

    def visit_If(self, node):
        lbl_else = self.new_label()
        lbl_fim = self.new_label()
        self.visit(node.cond)
        self.emit_text(f"  beqz $t0, {lbl_else}")
        for s in node.corpo_se: self.visit(s)
        self.emit_text(f"  b {lbl_fim}")
        self.emit_text(f"{lbl_else}:")
        if node.corpo_senao:
            for s in node.corpo_senao: self.visit(s)
        self.emit_text(f"{lbl_fim}:")

    def visit_While(self, node):
        lbl_ini = self.new_label()
        lbl_fim = self.new_label()
        self.emit_text(f"{lbl_ini}:")
        self.visit(node.cond)
        self.emit_text(f"  beqz $t0, {lbl_fim}")
        for s in node.corpo: self.visit(s)
        self.emit_text(f"  b {lbl_ini}")
        self.emit_text(f"{lbl_fim}:")

    def visit_Retorne(self, node):
        if node.valor:
            self.visit(node.valor)
            self.emit_text("  move $v0, $t0")
        self.emit_text("  move $sp, $fp")
        self.emit_text("  lw $ra, -8($sp)")
        self.emit_text("  lw $fp, -4($sp)")
        self.emit_text("  jr $ra")

    # --- IMPLEMENTAÇÃO V3: Cast ---
    def visit_Cast(self, node):
        self.visit(node.expressao)
        # Em MIPS simulado, int e float acabam sendo bytes iguais em registradores gerais
        # A conversão real exigiria coprocessador 1, aqui apenas passamos o valor.

    # --- IMPLEMENTAÇÃO V1: For ---
    def visit_For(self, node):
        lbl_cond = self.new_label()
        lbl_fim = self.new_label()
        self.visit(node.init)
        self.emit_text(f"{lbl_cond}:")
        self.visit(node.cond)
        self.emit_text(f"  beqz $t0, {lbl_fim}")
        for s in node.corpo: self.visit(s)
        self.visit(node.inc)
        self.emit_text(f"  b {lbl_cond}")
        self.emit_text(f"{lbl_fim}:")

    # --- IMPLEMENTAÇÃO V2: Vetores ---
    def visit_VetorDecl(self, node):
        # Aloca espaço na pilha
        qtd = int(node.tamanho.valor)
        bytes_total = qtd * 4
        self.stack_size += bytes_total
        self.emit_text(f"  addiu $sp, $sp, -{bytes_total}")
        self.vars_offset[node.nome] = -self.stack_size

    def visit_VetorAtrib(self, node):
        # Calc índice
        self.visit(node.indice)
        self.emit_text("  move $t1, $t0")  # Índice em t1
        # Calc valor
        self.emit_text("  subu $sp, $sp, 4");
        self.emit_text("  sw $t1, ($sp)")  # Salva t1
        self.visit(node.valor)
        self.emit_text("  lw $t1, ($sp)");
        self.emit_text("  addu $sp, $sp, 4")  # Recupera t1

        # Endereço = Base + (Indice * 4)
        base_off = self.vars_offset[node.nome]
        self.emit_text(f"  mul $t1, $t1, 4")
        self.emit_text(f"  addiu $t2, $fp, {base_off}")
        self.emit_text("  addu $t2, $t2, $t1")  # t2 = Endereço final
        self.emit_text("  sw $t0, ($t2)")

    def visit_VetorUso(self, node):
        self.visit(node.indice)
        self.emit_text("  move $t1, $t0")
        base_off = self.vars_offset[node.nome]
        self.emit_text(f"  mul $t1, $t1, 4")
        self.emit_text(f"  addiu $t2, $fp, {base_off}")
        self.emit_text("  addu $t2, $t2, $t1")
        self.emit_text("  lw $t0, ($t2)")