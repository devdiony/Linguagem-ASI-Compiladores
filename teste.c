#include <stdio.h>
#include <string.h>
#include <stdbool.h>

int main(void) {
    int contador = 0;
    float saldo = 150.75;
    double pi_preciso = 3.1415926535;
    char letra = 'A';
    bool ativo = true;
    char mensagem[256] = "Ola ASI!";
    float notas[5];
    char tabuleiro[3][3];
    notas[0] = 9.5;
    notas[1] = 7.0;
    tabuleiro[0][0] = 'X';
    tabuleiro[1][1] = 'O';
    int calculo = (10 + (2 * 5));
    int resultado_bool = (ativo + 5);
    if ((saldo > 100.0)) {
        printf("%s", "Saldo maior que 100.");
    }
    else {
        printf("%s", "Saldo baixo.");
    }
    if ((ativo == false)) {
        printf("%s", "Sistema inativo.");
    }
    printf("%s", "Contagem (while):");
    while ((contador < 3)) {
        printf("%s", " ");
        printf("%d", contador);
        contador = (contador + 1);
    }
    printf("%s", "
");
    printf("%s", "Iteracao (for):");
    int i = 0;
    for (; (i < 2); i = (i + 1)) {
        printf("%s", " ");
        printf("%d", i);
        notas[(i + 2)] = 8.0;
    }
    printf("%s", "
");
    char buffer_pequeno[10];
    strcpy(buffer_pequeno, "1234567890");
    printf("%s", "Conteudo (potencialmente corrompido) do buffer: ");
    printf("%d", buffer_pequeno);
    printf("%s", "
Fim do programa ASI.
");
    return 0;
}
