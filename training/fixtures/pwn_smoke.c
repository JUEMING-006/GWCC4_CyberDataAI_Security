#include <stdio.h>
#include <unistd.h>

__attribute__((noinline)) void win(void) {
    const char message[] = "PWN_SMOKE_WIN\n";
    write(1, message, sizeof(message) - 1);
    _exit(0);
}

int main(void) {
    char buffer[64];
    setvbuf(stdout, NULL, _IONBF, 0);
    write(1, "PWN_SMOKE_INPUT\n", 16);
    read(0, buffer, 256);
    write(1, "PWN_SMOKE_DONE\n", 15);
    return 0;
}
