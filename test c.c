
#include <time.h>
#include <stdio.h>
#include <stdlib.h>
int main(void) {
    struct timespec delay = {
        .tv_sec = 0,
        .tv_nsec = 50L * 1000 * 1000  // 50 ms in nanoseconds
    };
    int len_name;
    printf("enter a number: ");
    if (scanf("%d", &len_name) != 1) {
        len_name = 10;
    }

    char *name = malloc(len_name*sizeof(char));
    printf("%d\n",len_name);
    if (name == NULL) {
        printf("memory allocation failed NAME");
        return 1;
    }
    for (int i = 0; i < len_name; i++){
        name[i] = '+';
    }
    for (int i = 0; i < len_name; i++)
    {
        printf("%c", name[i]);
    }
    free(name);
    printf("\n");
    return 0;
}
