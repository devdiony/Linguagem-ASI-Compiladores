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
# main.py - Pipeline V3
# ------------------------------

from lexer import Lexer
from parser import Parser, Literal  # Import Literal para o Otimizador
from semantic import SemanticAnalyzer, SemanticError
from asm_generator import MIPSGenerator


# Otimização O1: Constant Folding
def optimize_ast(node):
    if type(node).__name__ == 'BinOp':
        esq = optimize_ast(node.esq)
        dir = optimize_ast(node.dir)
        if type(esq).__name__ == 'Literal' and type(dir).__name__ == 'Literal':
            val = 0
            if node.op == '+':
                val = esq.valor + dir.valor
            elif node.op == '*':
                val = esq.valor * dir.valor
            elif node.op == '-':
                val = esq.valor - dir.valor
            elif node.op == '/':
                val = esq.valor // dir.valor
            print(f"[O1] Otimizando: {esq.valor} {node.op} {dir.valor} -> {val}")
            return Literal(val, esq.tipo)
        return node
    return node


def compilar_v3(arquivo, otimizacao=0):
    print(f"--- Compilando {arquivo} (V3 - Assembly MIPS) [Nível Otimização: O{otimizacao}] ---")
    with open(arquivo, 'r') as f:
        cod = f.read()

    # 1. Lexer
    lex = Lexer(cod)
    try:
        tokens = lex.criar_tokens()
    except SyntaxError as e:
        print(e); return

    # 2. Parser
    par = Parser(tokens)
    try:
        ast = par.parse()
    except SyntaxError as e:
        print(e); return

    # 3. Semântica
    sem = SemanticAnalyzer()
    try:
        sem.visit(ast)
        print(">> Análise Semântica: Sucesso.")
    except SemanticError as e:
        print(f">> ERRO SEMÂNTICO: {e}");
        return

    # 4. Otimização
    if otimizacao >= 1:
        print(">> Aplicando Otimização O1 (Constant Folding)...")
        for decl in ast.declaracoes:
            if hasattr(decl, 'valor') and decl.valor:
                decl.valor = optimize_ast(decl.valor)

    # 5. Geração Assembly
    gen = MIPSGenerator()
    try:
        asm = gen.generate(ast)
    except Exception as e:
        print(f"ERRO GERAÇÃO: {e}")
        import traceback
        traceback.print_exc()
        return

    out = arquivo.replace('.asi', '.asm')
    with open(out, 'w') as f:
        f.write(asm)
    print(f">> Assembly gerado em: {out}")
    print("-" * 20)
    print(asm)


if __name__ == "__main__":
    # Gera arquivo de teste completo
    with open("teste_v3.asi", "w") as f:
        f.write("""
        funcao main() {
            // TESTE V2: VETORES
            // Cria vetor tamanho 5
            meu_vetor[5].inteiro;

            // TESTE V1: LOOP FOR (PARA)
            // Obs: Sintaxe exige ; após o incremento no parser
            ate(i.inteiro = 0; i < 5; i = i + 1;) {
                meu_vetor[i] = i * 10;
            }

            // TESTE V3: CASTING + CONSTANT FOLDING
            x.inteiro = 10 + 5;
            y.decimal = 3.99;
            z.inteiro = (inteiro) y; // Cast float -> int

            res.inteiro = meu_vetor[2]; // Deve ser 20
            escreva(res);
            escreva(z); // Deve ser 3
        }
        """)

    compilar_v3("teste_v3.asi", otimizacao=1)