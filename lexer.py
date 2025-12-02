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
# lexer.py
# ------------------------------
# Lexer da linguagem ASI
# ------------------------------

import re


class Token:
    def __init__(self, tipo, valor, linha=None, coluna=None):
        self.tipo = tipo
        self.valor = valor
        self.linha = linha
        self.coluna = coluna

    def __repr__(self):
        return f"Token({self.tipo}, '{self.valor}', L{self.linha}:C{self.coluna})"


class Lexer:
    def __init__(self, codigo_fonte):
        self.codigo_fonte = codigo_fonte
        self.tokens = []
        self.linha_atual = 1

        self.token_specs = [
            # Ignorar
            ('NOVA_LINHA', r'\r\n|\n|\r'),
            ('ESPACO', r'[ \t]+'),
            ('COMENTARIO', r'//.*'),

            # Palavras-chave
            ('KW_SE', r'se\b'),
            ('KW_SENAO', r'(?:eSe|senao|else)\b'),
            ('KW_ENQUANTO', r'ateQue\b'),
            ('KW_PARA', r'ate\b'),
            ('KW_ESCREVA', r'escreva\b'),
            ('KW_FUNCAO', r'funcao\b'),  # NOVO
            ('KW_RETORNE', r'retorne\b'),  # NOVO

            # Tipos
            ('TIPO_INT', r'inteiro\b'),
            ('TIPO_FLOAT', r'decimal\b'),
            ('TIPO_BOOL', r'booleano\b'),
            ('TIPO_CHAR', r'caractere\b'),
            ('TIPO_VOID', r'vazio\b'),  # NOVO

            # Literais
            ('LIT_BOOL', r'verdadeiro\b|falso\b'),
            ('LIT_FLOAT', r'\d+\.\d+'),
            ('LIT_INT', r'\d+'),
            ('LIT_CHAR', r"'([^'\\]|\\.)'"),
            ('LIT_STRING', r'"([^"\\]|\\.)*"'),

            # Operadores
            ('OP_REL', r'<=|>=|==|!=|>|<'),
            ('OP_ARIT', r'\+|-|\*|/'),
            ('ATRIB', r'='),
            ('PV', r';'),
            ('PONTO', r'\.'),
            ('VIRGULA', r','),
            ('ABRE_PAR', r'\('),
            ('FECHA_PAR', r'\)'),
            ('ABRE_CHAVE', r'\{'),
            ('FECHA_CHAVE', r'\}'),
            ('ABRE_COL', r'\['),
            ('FECHA_COL', r'\]'),

            ('ID', r'[a-zA-Z_][a-zA-Z0-9_]*'),
            ('ERRO', r'.'),
        ]

        regex_parts = []
        for name, pattern in self.token_specs:
            regex_parts.append(f'(?P<{name}>{pattern})')
        self.regex = re.compile('|'.join(regex_parts))

    def criar_tokens(self):
        pos_linha_inicio = 0
        for match in self.regex.finditer(self.codigo_fonte):
            tipo = match.lastgroup
            valor = match.group()

            if tipo == 'NOVA_LINHA':
                self.linha_atual += 1
                pos_linha_inicio = match.end()
                continue
            elif tipo in ('ESPACO', 'COMENTARIO'):
                continue
            elif tipo == 'ERRO':
                coluna = match.start() - pos_linha_inicio + 1
                raise SyntaxError(f"Erro Léxico: Caractere ilegal '{valor}' na linha {self.linha_atual}")

            if tipo in ['LIT_CHAR', 'LIT_STRING']:
                valor = valor[1:-1]

            coluna = match.start() - pos_linha_inicio + 1
            self.tokens.append(Token(tipo, valor, self.linha_atual, coluna))

        return self.tokens