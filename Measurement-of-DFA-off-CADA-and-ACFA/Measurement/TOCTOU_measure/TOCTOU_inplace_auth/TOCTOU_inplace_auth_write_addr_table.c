#include "write_addr_table.h"

#ifndef CADA_WRITE_RANGE_ENABLED
#define CADA_WRITE_RANGE_ENABLED 1u
#endif

__attribute__((section(".tcm:rodata"))) const uint16_t cada_write_range_enabled = CADA_WRITE_RANGE_ENABLED;
__attribute__((section(".tcm:rodata"))) const uint16_t cada_site_write_range_count = 9u;
__attribute__((section(".tcm:rodata"))) const cada_site_write_range_t cada_site_write_ranges[] = {
    { 0x441au, 0x43e4u, 0x43e4u },
    { 0x443au, 0x2c00u, 0x2c00u },
    { 0x443au, 0x2c02u, 0x2c02u },
    { 0x443au, 0x2c04u, 0x2c04u },
    { 0x443au, 0x2c06u, 0x2c06u },
    { 0x446eu, 0x2c08u, 0x2c08u },
    { 0x4484u, 0x2c08u, 0x2c08u },
    { 0x4496u, 0x43f6u, 0x43f6u },
    { 0x4530u, 0x43f6u, 0x43f6u },
};

__attribute__((section(".tcm:rodata"))) const uint16_t cada_global_write_range_count = 13u;
__attribute__((section(".tcm:rodata"))) const cada_global_write_range_t cada_global_write_ranges[] = {
    { 0x2c00u, 0x2c00u },
    { 0x2c02u, 0x2c02u },
    { 0x2c04u, 0x2c04u },
    { 0x2c06u, 0x2c06u },
    { 0x2c08u, 0x2c08u },
    { 0x43e2u, 0x43e2u },
    { 0x43e4u, 0x43e4u },
    { 0x43e6u, 0x43e6u },
    { 0x43eau, 0x43eau },
    { 0x43ecu, 0x43ecu },
    { 0x43eeu, 0x43eeu },
    { 0x43f2u, 0x43f2u },
    { 0x43f6u, 0x43f6u },
};
