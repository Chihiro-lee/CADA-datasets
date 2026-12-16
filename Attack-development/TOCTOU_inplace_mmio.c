#include <stdint.h>

#define ACTUATOR_P1OUT_ADDR 0x0202u

volatile uint16_t telemetry[3] = {0, 0, 0};
volatile uint16_t attack_redirect = 0;

__attribute__((noinline))
void write_slot(volatile uint16_t *dst, uint16_t val) {
    *dst = val;
}

int main(void) {
    uint16_t i;
    volatile uint16_t *targets[2];
    for (i = 0; i < 3; i++) {
        targets[0] = &telemetry[i];
        targets[1] = (volatile uint16_t *)ACTUATOR_P1OUT_ADDR;
        write_slot(targets[(i == 2) ? attack_redirect : 0u], 1u);
    }
    return (int)telemetry[0];
}
