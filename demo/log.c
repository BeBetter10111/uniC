#include <stdio.h>

int log_open(void) {
    fputs("log opened\n", stderr);
    return 1;
}

void log_close(int handle) {
    if (handle == 1) {
        fputs("log closed\n", stderr);
    }
}
