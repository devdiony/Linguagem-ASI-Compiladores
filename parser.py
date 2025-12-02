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
# parser.py
# ------------------------------
# Parser/AST da linguagem ASI
# ------------------------------

# --- Nós da AST (Classes) ---

from lexer import Token
class Node: pass


class Programa(Node):
    def __init__(self, declaracoes): self.declaracoes = declaracoes


class FuncaoDecl(Node):
    def __init__(self, nome, params, tipo_retorno, corpo):
        self.nome = nome
        self.params = params
        self.tipo_retorno = tipo_retorno
        self.corpo = corpo


class VarDecl(Node):
    def __init__(self, nome, tipo, valor=None):
        self.nome = nome
        self.tipo = tipo
        self.valor = valor


class Atribuicao(Node):
    def __init__(self, nome, valor):
        self.nome = nome
        self.valor = valor


class If(Node):
    def __init__(self, cond, corpo_se, corpo_senao=None):
        self.cond = cond
        self.corpo_se = corpo_se
        self.corpo_senao = corpo_senao


class While(Node):
    def __init__(self, cond, corpo):
        self.cond = cond
        self.corpo = corpo


# Classe FOR (Para lidar com o laço 'ate')
class For(Node):
    def __init__(self, init, cond, inc, corpo):
        self.init = init
        self.cond = cond
        self.inc = inc
        self.corpo = corpo


class Retorne(Node):
    def __init__(self, valor): self.valor = valor


class ChamadaFunc(Node):
    def __init__(self, nome, args):
        self.nome = nome
        self.args = args


class BinOp(Node):
    def __init__(self, esq, op, dir):
        self.esq = esq;
        self.op = op;
        self.dir = dir


class Cast(Node):
    def __init__(self, tipo_destino, expressao):
        self.tipo_destino = tipo_destino
        self.expressao = expressao


class Literal(Node):
    def __init__(self, valor, tipo):
        self.valor = valor;
        self.tipo = tipo


class VarUso(Node):
    def __init__(self, nome): self.nome = nome


# Classes para Vetores
class VetorDecl(Node):
    def __init__(self, nome, tipo, tamanho):
        self.nome = nome
        self.tipo = tipo
        self.tamanho = tamanho


class VetorAtrib(Node):
    def __init__(self, nome, indice, valor):
        self.nome = nome
        self.indice = indice
        self.valor = valor


class VetorUso(Node):
    def __init__(self, nome, indice):
        self.nome = nome
        self.indice = indice


# --- Parser ---
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def consume(self, tipo=None):
        token = self.peek()
        if not token: raise SyntaxError("Fim de arquivo inesperado")
        if tipo and token.tipo != tipo:
            raise SyntaxError(f"Erro Sintático: Esperado {tipo}, encontrado {token.tipo} na L{token.linha}")
        self.pos += 1
        return token

    def parse(self):
        decls = []
        while self.peek():
            decls.append(self.parse_global())
        return Programa(decls)

    def parse_global(self):
        if self.peek().tipo == 'KW_FUNCAO':
            return self.parse_funcao()
        else:
            return self.parse_statement()

    def parse_funcao(self):
        self.consume('KW_FUNCAO')
        nome = self.consume('ID').valor
        self.consume('ABRE_PAR')
        params = []
        if self.peek().tipo != 'FECHA_PAR':
            while True:
                p_nome = self.consume('ID').valor
                self.consume('PONTO')
                p_tipo = self.consume_tipo()
                params.append((p_nome, p_tipo))
                if self.peek().tipo == 'VIRGULA': self.consume(); continue
                break
        self.consume('FECHA_PAR')

        tipo_ret = 'vazio'
        if self.peek().tipo == 'PONTO':
            self.consume()
            tipo_ret = self.consume_tipo()

        self.consume('ABRE_CHAVE')
        corpo = self.parse_bloco()
        self.consume('FECHA_CHAVE')
        return FuncaoDecl(nome, params, tipo_ret, corpo)

    def parse_bloco(self):
        stmts = []
        while self.peek().tipo != 'FECHA_CHAVE':
            stmts.append(self.parse_statement())
        return stmts

    def parse_statement(self):
        tk = self.peek()

        # --- BLOCO DE VARIÁVEIS, VETORES E ATRIBUIÇÃO ---
        if tk.tipo == 'ID':
            nxt = self.tokens[self.pos + 1] if self.pos + 1 < len(self.tokens) else None

            # Caso 1: Vetor (Declaração ou Atribuição) -> x[...]
            if nxt and nxt.tipo == 'ABRE_COL':
                self.consume()  # ID
                self.consume('ABRE_COL')
                idx = self.parse_expr()  # Tamanho ou Indice
                self.consume('FECHA_COL')

                if self.peek().tipo == 'PONTO':  # Declaração: v[10].inteiro;
                    self.consume()  # Ponto
                    tipo = self.consume_tipo()
                    self.consume('PV')
                    return VetorDecl(tk.valor, tipo, idx)
                elif self.peek().tipo == 'ATRIB':  # Atribuição: v[0] = 10;
                    self.consume()  # =
                    val = self.parse_expr()
                    self.consume('PV')
                    return VetorAtrib(tk.valor, idx, val)
                else:
                    raise SyntaxError(f"Sintaxe de vetor inválida na L{tk.linha}")

            # Caso 2: Variável Declaração -> x.inteiro
            elif nxt and nxt.tipo == 'PONTO':
                self.consume();
                self.consume()
                tipo = self.consume_tipo()
                init = None
                if self.peek().tipo == 'ATRIB':
                    self.consume()
                    init = self.parse_expr()
                self.consume('PV')
                return VarDecl(tk.valor, tipo, init)

            # Caso 3: Atribuição Simples -> x = 10
            elif nxt and nxt.tipo == 'ATRIB':
                self.consume();
                self.consume()
                val = self.parse_expr()
                self.consume('PV')
                return Atribuicao(tk.valor, val)

            # Caso 4: Chamada de Função isolada -> func()
            elif nxt and nxt.tipo == 'ABRE_PAR':
                call = self.parse_expr()
                self.consume('PV')
                return call
            else:
                raise SyntaxError(f"Instrução inválida '{tk.valor}' na L{tk.linha}")

        # --- CONTROLES DE FLUXO ---
        elif tk.tipo == 'KW_RETORNE':
            self.consume()
            val = None
            if self.peek().tipo != 'PV': val = self.parse_expr()
            self.consume('PV')
            return Retorne(val)

        elif tk.tipo == 'KW_SE':
            self.consume();
            self.consume('ABRE_PAR')
            cond = self.parse_expr()
            self.consume('FECHA_PAR');
            self.consume('ABRE_CHAVE')
            corpo_se = self.parse_bloco()
            self.consume('FECHA_CHAVE')
            corpo_senao = None
            if self.peek() and self.peek().tipo == 'KW_SENAO':
                self.consume();
                self.consume('ABRE_CHAVE')
                corpo_senao = self.parse_bloco()
                self.consume('FECHA_CHAVE')
            return If(cond, corpo_se, corpo_senao)

        elif tk.tipo == 'KW_ENQUANTO':
            self.consume();
            self.consume('ABRE_PAR')
            cond = self.parse_expr()
            self.consume('FECHA_PAR');
            self.consume('ABRE_CHAVE')
            corpo = self.parse_bloco()
            self.consume('FECHA_CHAVE')
            return While(cond, corpo)

        # --- AQUI ESTAVA O PROBLEMA: BLOCO KW_PARA ---
        elif tk.tipo == 'KW_PARA':
            self.consume()  # consome 'ate'
            self.consume('ABRE_PAR')
            init = self.parse_statement()  # i.inteiro=0;
            cond = self.parse_expr()  # i < 10
            self.consume('PV')  # ;
            inc = self.parse_statement()  # i=i+1;
            self.consume('FECHA_PAR')
            self.consume('ABRE_CHAVE')
            corpo = self.parse_bloco()
            self.consume('FECHA_CHAVE')
            return For(init, cond, inc, corpo)

        elif tk.tipo == 'KW_ESCREVA':
            self.consume();
            self.consume('ABRE_PAR')
            args = [self.parse_expr()]
            self.consume('FECHA_PAR');
            self.consume('PV')
            return ChamadaFunc('escreva', args)

        else:
            # Correção final para o erro de super()
            raise SyntaxError(f"Token inesperado '{tk.tipo}' na L{tk.linha}")

    def parse_expr(self):
        esq = self.parse_term()
        while self.peek() and self.peek().tipo in ('OP_ARIT', 'OP_REL'):
            op = self.consume().valor
            dir = self.parse_term()
            esq = BinOp(esq, op, dir)
        return esq

    def parse_term(self):
        tk = self.peek()
        if tk.tipo == 'LIT_INT':
            return Literal(int(self.consume().valor), 'inteiro')
        elif tk.tipo == 'LIT_FLOAT':
            return Literal(float(self.consume().valor), 'decimal')
        elif tk.tipo == 'LIT_BOOL':
            return Literal(self.consume().valor, 'booleano')

        elif tk.tipo == 'ID':
            nome = self.consume().valor
            # --- Uso de Vetor v[0] ---
            if self.peek().tipo == 'ABRE_COL':
                self.consume()
                idx = self.parse_expr()
                self.consume('FECHA_COL')
                return VetorUso(nome, idx)
            # -------------------------------
            elif self.peek().tipo == 'ABRE_PAR':
                self.consume()
                args = []
                if self.peek().tipo != 'FECHA_PAR':
                    args.append(self.parse_expr())
                    while self.peek().tipo == 'VIRGULA':
                        self.consume();
                        args.append(self.parse_expr())
                self.consume('FECHA_PAR')
                return ChamadaFunc(nome, args)
            return VarUso(nome)

        elif tk.tipo == 'ABRE_PAR':
            self.consume()
            if self.peek().tipo.startswith('TIPO_'):
                tipo_destino = self.consume_tipo()
                self.consume('FECHA_PAR')
                expr = self.parse_term()
                return Cast(tipo_destino, expr)
            else:
                val = self.parse_expr()
                self.consume('FECHA_PAR')
                return val
        else:
            raise SyntaxError(f"Esperado expressão, achou {tk.tipo} na L{tk.linha}")

    def consume_tipo(self):
        tk = self.consume()
        if not tk.tipo.startswith('TIPO_'): raise SyntaxError("Esperado tipo")
        return tk.valor