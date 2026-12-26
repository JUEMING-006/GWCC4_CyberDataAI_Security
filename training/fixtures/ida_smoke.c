#include <stdio.h>

static int check_code(int value) {
    return value == 0x1337;
}

int main(void) {
    int candidate = 0;
    puts("CTF training fixture");
    if (check_code(candidate)) {
        puts("flag{training_fixture_only}");
    } else {
        puts("try again");
    }
    return 0;
}
