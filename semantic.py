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
# semantic.py
# ------------------------------
# Semantic Table - VERSÃO FINAL
# ------------------------------

class SemanticError(Exception): pass

class SymbolTable:
    def __init__(self, parent=None):
        self.symbols = {}
        self.parent = parent

    def define(self, name, type_info):
        self.symbols[name] = type_info

    def lookup(self, name):
        if name in self.symbols: return self.symbols[name]
        if self.parent: return self.parent.lookup(name)
        return None

class SemanticAnalyzer:
    def __init__(self):
        self.global_scope = SymbolTable()
        self.current_scope = self.global_scope
        self.functions = {}

    def visit(self, node):
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        raise Exception(f"No visit_{type(node).__name__} method")

    def visit_Programa(self, node):
        for decl in node.declaracoes: self.visit(decl)

    def visit_FuncaoDecl(self, node):
        if node.nome in self.functions:
            raise SemanticError(f"Erro: Função '{node.nome}' já declarada.")
        self.functions[node.nome] = {'ret': node.tipo_retorno, 'params': [p[1] for p in node.params]}
        prev_scope = self.current_scope
        self.current_scope = SymbolTable(prev_scope)
        for p_nome, p_tipo in node.params:
            self.current_scope.define(p_nome, p_tipo)
        for stmt in node.corpo: self.visit(stmt)
        self.current_scope = prev_scope

    def visit_VarDecl(self, node):
        if node.nome in self.current_scope.symbols:
            raise SemanticError(f"Erro: Variável '{node.nome}' já declarada.")
        self.current_scope.define(node.nome, node.tipo)
        if node.valor:
            self.visit(node.valor)

    def visit_Atribuicao(self, node):
        if not self.current_scope.lookup(node.nome):
            raise SemanticError(f"Erro: Variável '{node.nome}' não declarada.")
        self.visit(node.valor)

    def visit_BinOp(self, node):
        t1 = self.visit(node.esq)
        t2 = self.visit(node.dir)
        # Simplificação: se tem decimal, vira decimal
        if t1 == 'decimal' or t2 == 'decimal': return 'decimal'
        return 'inteiro'

    def visit_Cast(self, node):
        self.visit(node.expressao)
        return node.tipo_destino

    def visit_Literal(self, node):
        return node.tipo

    def visit_VarUso(self, node):
        tipo = self.current_scope.lookup(node.nome)
        if not tipo: raise SemanticError(f"Uso de variável não declarada: {node.nome}")
        return tipo

    def visit_ChamadaFunc(self, node):
        if node.nome == 'escreva': return 'vazio'
        if node.nome not in self.functions:
            raise SemanticError(f"Função '{node.nome}' não definida")
        return self.functions[node.nome]['ret']

    def visit_If(self, node):
        self.visit(node.cond)
        for s in node.corpo_se: self.visit(s)
        if node.corpo_senao:
            for s in node.corpo_senao: self.visit(s)

    def visit_While(self, node):
        self.visit(node.cond)
        for s in node.corpo: self.visit(s)

    def visit_Retorne(self, node):
        if node.valor: self.visit(node.valor)

    # --- NOVOS MÉTODOS (V1 e V2) ---
    def visit_For(self, node):
        self.visit(node.init)
        self.visit(node.cond)
        self.visit(node.inc)
        for s in node.corpo: self.visit(s)

    def visit_VetorDecl(self, node):
        if node.nome in self.current_scope.symbols:
            raise SemanticError(f"Vetor '{node.nome}' já existe.")
        self.current_scope.define(node.nome, 'vetor')

    def visit_VetorAtrib(self, node):
        if not self.current_scope.lookup(node.nome):
            raise SemanticError(f"Vetor '{node.nome}' não declarado.")
        self.visit(node.indice)
        self.visit(node.valor)

    def visit_VetorUso(self, node):
        if not self.current_scope.lookup(node.nome):
            raise SemanticError(f"Vetor '{node.nome}' não declarado.")
        self.visit(node.indice)
        return 'inteiro'