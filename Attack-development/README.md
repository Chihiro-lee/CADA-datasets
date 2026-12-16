# Attack Development Benchmarks

This directory inventories 12 source examples from the evaluation corpus. These files do not attest to results from any particular linked image.

**Source identity.** Six files match same-named application sources byte for byte. Two DF files have the same tokens after ignoring whitespace and comments. The `ACFA_demo_attack.c` and `syringe_pump_acfa_attack.c` application copies differ in a `volatile` qualifier. Two additional in-place examples have no matching application file. Record the exact source and build identity when associating a result with this collection. The [Table V and VI results](../README.md#which-results-apply-to-which-build) apply to the measured images and the specified input groups. The source inventory alone cannot establish which image produced a measurement.

## Complete File Inventory

| File | Paper Name | Dataset | Attack Category | Vulnerability / Attack Mechanism | How CADA Detects / Blocks It |
|---|---|---|---|---|---|
| `syringePump_oat_attack.c` | `syringePump_OAT_atk` | `S2` | Control-Flow Hijacking | Stack buffer overflow in `read_data()` overwrites the saved return address with an attacker-selected target (`0xFEC2`). | Runtime control-transfer boundary check (`check_cf_target`) intercepts out-of-range target or verifier detects mismatched `address_xor` CF evidence. |
| `syringe_pump_acfa_attack.c` | `syringePump_ACFA_atk` | `S2` | Control-Flow Hijacking | Stack buffer overflow in `read_data()` overwrites the saved return address with `0xFED2`. | Runtime control-transfer boundary check intercepts invalid target or verifier detects mismatched `address_xor` CF evidence. |
| `ACFA_demo_attack.c` | `ACFA_demo_atk` | `S2` | Control-Flow Hijacking | Adapted ACFA password-check demo; crafted `user_input` overflows `entry[4]` to hijack `waitForPassword()` return flow. | Verifier detects invalid control-flow XOR digest (`address_xor`) and anomalous memory-write count (`R8`). |
| `TOCTOU_attack1.c` | `TOCTOU_atk1` | `S2` | Extra-Write TOCTOU | Targets `8bit2dimMatrix`; between attestation checks, an unauthorized code update runs malicious code and restores the benign binary before attestation. | Cumulative memory-write count `R8` deviates from offline `[min, max]` range at subsequent CF events (`131` vs `129` on first event). |
| `TOCTOU_attack2.c` | `TOCTOU_atk2` | `S2` | Extra-Write TOCTOU | Targets `16bit2dimMatrix`; transient malicious update and restoration between consecutive attestation challenges. | Cumulative memory-write count `R8` exceeds the benign range recorded in `TOCTOU2_count.txt`. |
| `TOCTOU_attack3.c` | `TOCTOU_atk3` | `S2` | Extra-Write TOCTOU | Targets `bitcount`; transient malicious update and restoration between consecutive attestation challenges. | Cumulative memory-write count `R8` exceeds the benign range recorded in `TOCTOU3_count.txt`. |
| `TOCTOU_attack4.c` | `TOCTOU_atk4` | `S2` | Extra-Write TOCTOU | Targets `32bitMath`; transient malicious update and restoration between consecutive attestation challenges. | Cumulative memory-write count `R8` exceeds the benign range recorded in `TOCTOU4_count.txt`. |
| `TOCTOU_attack5.c` | `TOCTOU_atk5` | `S2` | Extra-Write TOCTOU | Targets `matrixMultiplication`; transient malicious update and restoration between consecutive attestation challenges. | Cumulative memory-write count `R8` exceeds the benign range recorded in `TOCTOU5_count.txt`. |
| `TOCTOU_inplace_auth.c` | `TOCTOU_inplace_auth` | `S2` (ext.) | Same-Write-Count In-Place TOCTOU | Redirects an existing legitimate store site from `sensor_buf[3]` (`0x2C06`) to `auth_flag` (`0x2C08`) without introducing any extra writes (identical hardware `R8 = 14`, E2E full-trace count `60`, and identical CF digest). | With WR-on, `check_write_addr_range` in the TCM rejects the store before it executes because the target is outside the intervals for that return PC. On the host, `database_verify.py unified` checks the write addresses supplied in a trace. |
| `TOCTOU_inplace_mmio.c` | `TOCTOU_inplace_mmio` | `S2` (ext.) | Same-Write-Count In-Place TOCTOU | Redirects an existing legitimate store site from `telemetry` (`0x2C00–0x2C04`) to non-privileged MMIO (`P1OUT = 0x0202`) without introducing any extra writes (identical hardware `R8 = 10`, E2E full-trace count `44`). | With WR-on, `check_write_addr_range` in the TCM rejects the store before it executes because the target is outside the intervals for that return PC. On the host, `database_verify.py unified` checks the write addresses supplied in a trace. |
| `DF_attack_global.c` | `DF_atk_global` | `S5` | Data-Only Attack (Global) | Unbounded copy from 11-byte `user_input` overflows 5-byte `global_array` into adjacent global variable `total` without altering control flow. | Detected by `R5` data input log mismatch (22 logged bytes with extra out-of-range reads `0x06–0x10` vs. benign 12 bytes), elevated `R8` memory-write count (`11` vs. benign `1–6`), and out-of-range store address targeting `&total`. |
| `DF_attack_local.c` | `DF_atk_local` | `S5` | Data-Only Attack (Local) | Unbounded copy from 11-byte `user_input` overflows stack buffer `settings[5]` into adjacent stack array `local[8]` (initialized to `{2,...,2}`) without corrupting the return address. | Detected directly by `R5` data input log (`local[0..4]` reads deviate from valid `0x02` to `0x06, 0x07, 0x08, 0x09, 0x10`), elevated `R8` memory-write count (`21` vs. benign `11–16`), and out-of-range store addresses. |

## Attack Design Details

### 1. Control-Flow Hijacking Attacks (`ACFA_demo_attack.c`, `syringePump_oat_attack.c`, `syringe_pump_acfa_attack.c`)

No publicly available MSP430F5529 control-flow-hijacking, data-only, or TOCTOU proof-of-concept exploit was available in public CVE repositories. We therefore construct buffer-overflow exploits and adapt the ACFA demonstration program to MSP430F5529. In the example below, crafted `user_input` overflows `entry[4]` inside `read_data()` to redirect the return target of `waitForPassword()`:

```c
#define TARGET_UPPER    0xfe
#define TARGET_LOWER    0xc2

char user_input[6] = {0x01, 0x02, 0x03,
                      TARGET_LOWER, TARGET_UPPER, '\r'};

void waitForPassword() {
    char entry[4] = {0, 0, 0, 0};
    read_data(entry);
    unsigned int i;
    for (i = 0; i < 4; i++) {
        total |= (pass[i] ^ entry[i]);
    }
}

void read_data(char *entry) {
    int i = 0;
    while (user_input[i] != '\r') {
        *(entry + i) = user_input[i];
        i++;
    }
}
```

### 2. Extra-Write TOCTOU Attacks (`TOCTOU_attack1.c`–`TOCTOU_attack5.c`)

Each TOCTOU benchmark targets a benign embedded kernel (`8bit2dimMatrix`, `16bit2dimMatrix`, `bitcount`, `32bitMath`, `matrixMultiplication`). The benign program is initially deployed and attested as healthy. Between consecutive verifier challenges, an adversary injects a malicious update (compiled with CADA's toolchain so it passes static verification), executes malicious writes, and then restores and re-launches the benign application. Even though the restored application's control-flow digest may match benign expectations, CADA's verifier detects the attack because the cumulative memory-write count `R8` deviates from the offline `[min, max]` memory-write count range bound to each control-flow event.

### 3. Same-Write-Count In-Place Write-Redirection TOCTOU Attacks (`TOCTOU_inplace_auth.c`, `TOCTOU_inplace_mmio.c`)

A stronger adversary may tamper with data using an existing legitimate store instruction without introducing any extra memory writes—yielding identical control-flow digests and identical write counts (hardware `R8 = 14` and `10`; E2E full-trace counts `60` and `44`, respectively). Both programs include a runtime flag (`attack_redirect = 0` for benign, `1` for attack) that redirects one store site's destination pointer to an unauthorized memory address (`auth_flag` at `0x2C08` or GPIO register `P1OUT` at `0x0202`). While legacy write-count-only checking cannot distinguish these runs, CADA's per-write-site write-address range guard (`check_write_addr_range`) intercepts both attacks in hardware before the illegal store executes.

### 4. Data-Only Attacks (`DF_attack_global.c`, `DF_attack_local.c`)

Both programs simulate non-control-data corruption via buffer overflow without modifying return addresses:
- In `DF_attack_local.c`, overflowing `settings[5]` overwrites stack array `local[0..4]` from `2` to `0x06..0x10`; when `local[j]` is subsequently read through indexed stack addressing, `DataReadLogging` records the corrupted `R5` values into upper Flash.
- In `DF_attack_global.c`, overflowing `global_array[5]` overwrites the adjacent global variable `total`; CADA detects the overflow through the anomalous `R5` dynamic read sequence of `user_input[i]` (`0x06..0x10` beyond the benign 5-byte payload), the increased `R8` write count (`11` vs. `1–6`), and the out-of-range store targeting `&total`.
