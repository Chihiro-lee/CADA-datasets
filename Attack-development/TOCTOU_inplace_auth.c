#include <stdint.h>

volatile uint16_t sensor_buf[4] = {0, 0, 0, 0};
volatile uint16_t auth_flag = 0;
volatile uint16_t mode_input = 0;
volatile uint16_t attack_redirect = 0;

__attribute__((noinline))
void record_sample(volatile uint16_t *dst, uint16_t val) {
    *dst = val;
}

int main(void) {
    uint16_t i;
    volatile uint16_t *targets[2];
    if (mode_input == 1) {
        auth_flag = 1;
    } else {
        auth_flag = 0;
    }
    for (i = 0; i < 4; i++) {
        targets[0] = &sensor_buf[i];
        targets[1] = &auth_flag;
        record_sample(targets[(i == 3) ? attack_redirect : 0u], 1u);
    }
    return (int)auth_flag;
}
