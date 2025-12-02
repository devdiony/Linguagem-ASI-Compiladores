#include <stdio.h>

int main() {
    int contador = 0;
    float saldo = 100.50;
    while ((contador < 5)) {
        printf("O contador é:  %d\n", contador);
        contador = (contador + 1);
    }
    for (int i = 0; (i < 3); i = (i + 1)) {
        printf("Iteração do for:  %d\n", i);
    }
    if ((saldo > 50.0)) {
        printf("Saldo suficiente.\n");
    }
    else {
        printf("Saldo insuficiente.\n");
    }
    
    return 0;
}
