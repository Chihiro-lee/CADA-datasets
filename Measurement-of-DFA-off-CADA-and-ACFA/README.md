# Measurement and Evaluation of `DFA-off CADA` and ACFA

[Figure 5 and 6 values](../figure_3_to_7_measurements.csv) distinguish the S2 and S3 measurements from the ACFA reference columns. The [measurement guide](../README.md#figure-measurements) explains the timing endpoints, repeated observations and size definitions. The archived cases in this directory serve a separate purpose.

**Version scope.** Table IV uses archived serial examples and ACFA logs. Table V separates a static model, a DFA-off board series, ten Full CADA in-place programs and five DFA-off S2 programs. The timing and size images for Figs. 5 and 6 have their own measurement endpoints. The [Full P5 evidence](../Formal-Verification-for-Security-Properties/README.md#complete-file-inventory) has a separate source manifest.

The eight S2 cases in Table II consist of three control-flow cases and five TOCTOU update cases. The ten in-place programs in Table V form a separate group. The directory contains offline measurements (`Measurement/`), observations and statistics (`Evaluation/`), ACFA logs (`ACFA_log/`) and the offline verifier (`database_verify.py`).

## Complete Directory & File Map

```text
Measurement-of-DFA-off-CADA-and-ACFA/
├── database_verify.py                                 # Offline verifier CLI (cf, df, unified JSON and stream modes)
├── ACFA_log/                                          # Reproduced ACFA verifier logs on Basys 3 FPGA (8 files)
│   ├── ACFA_demo_attack.log
│   ├── syringe_pump_acfa_attack.log
│   ├── syringePump_oat_attack.log
│   └── TOCTOU_attack{1..5}.log
├── Measurement/                                       # Offline verifier reference databases (benign ground truth)
│   ├── CF_mearsure/                                   # Offline CF + write-count DBs for the 3 S2 CFA benchmarks
│   │   ├── ACFA_demo_without_attack/
│   │   │   ├── ACFA_demo_CF_data.txt
│   │   │   └── ACFA_demo_TOCTOU_data.txt
│   │   ├── syringe_pump_acfa/
│   │   │   ├── syringe_pump_acfa_CF_data.txt
│   │   │   └── syringe_pump_acfa_TOCTOU_data.txt
│   │   └── syringe_pump_oat_data/
│   │       ├── syringe_pump_oat_CF_data.txt
│   │       └── syringe_pump_oat_TOCTOU_data.txt
│   └── TOCTOU_measure/                                # Offline CF + write-count + write-address DBs for TOCTOU benchmarks
│       ├── TOCTOU{1..5}/
│       │   ├── TOCTOU{1..5}_CF.txt
│       │   └── TOCTOU{1..5}_count.txt
│       ├── TOCTOU_inplace_auth/
│       │   ├── TOCTOU_inplace_auth_write_addr_ranges.json
│       │   └── TOCTOU_inplace_auth_write_addr_table.c
│       └── TOCTOU_inplace_mmio/
│           ├── TOCTOU_inplace_mmio_write_addr_ranges.json
│           └── TOCTOU_inplace_mmio_write_addr_table.c
└── Evaluation/                                        # Runtime attestation evidence & quantitative detection metrics
    ├── CF_runtime/                                    # Runtime evidence for the 3 S2 CFA attacks + 1,200-sample stats & details + 77 board evaluations
    │   ├── ACFA_demo_attack_data/ACFA_demo_attack_data.txt
    │   ├── syringe_pump_acfa_attack_data/syringe_pump_acfa_attack_data.txt
    │   ├── syringe_pump_oat_attack_data/syringe_pump_oat_attack_data.txt
    │   ├── cfa_s2_decisions.csv
    │   ├── cfa_hw_parity.csv
    │   └── cfa_s2_quantitative_metrics.json
    └── TOCTOU_runtime/                                # Runtime evidence for extra-write & in-place TOCTOU + 115 primary and 100 held-out cases
        ├── TOCTOU1_attack/TOCTOU1.txt
        ├── TOCTOU{2..5}_attack/TOCTOU{2..5}_attack_count_data.txt
        ├── TOCTOU_inplace_auth_attack/
        │   ├── TOCTOU_inplace_auth_hardware_evidence.json
        │   └── TOCTOU_inplace_auth_e2e_evidence.json
        ├── TOCTOU_inplace_mmio_attack/
        │   ├── TOCTOU_inplace_mmio_hardware_evidence.json
        │   └── TOCTOU_inplace_mmio_e2e_evidence.json
        ├── toctou_s2_sessions.csv
        └── toctou_s2_quantitative_metrics.json
```

## Detailed Explanation of Every File & Data Meaning

### 1. `database_verify.py`

For the current DFA-off image, `python3 database_verify.py stream capture.bin reference.json T` checks a series of uppercase UART requests against ordered `cada-evidence-v1` references for `DFA-off_CADA`. Use `T`, `U` or `R` to match the launch selection. Recompute references for the exact linked image, algorithm and pool. Read lists are empty in this variant. The text files and unified JSON exports below describe separate collections. They cannot be substituted directly for event references.

- **Purpose**: Standalone verifier script validating runtime evidence against offline measurements.
- **Usage**:
  - **CF + TOCTOU text mode**:
    ```bash
    python3 database_verify.py cf <runtime_data.txt> <CF_data.txt> <TOCTOU_count.txt>
    ```
    Example:
    ```bash
    python3 database_verify.py cf Evaluation/TOCTOU_runtime/TOCTOU1_attack/TOCTOU1.txt Measurement/TOCTOU_measure/TOCTOU1/TOCTOU1_CF.txt Measurement/TOCTOU_measure/TOCTOU1/TOCTOU1_count.txt
    ```
  - **Unified JSON mode** (supports valid write address ranges for individual instructions and calibrated offline measurement databases):
    ```bash
    python3 database_verify.py unified <trace.json> <verifier_db.json>
    ```

### 2. `ACFA_log/*.log` (8 files)
- **Purpose**: Raw verifier console logs captured from our reproduced ACFA deployment on a Basys 3 FPGA board for all 8 `S2` attack benchmarks (`ACFA_demo_attack`, `syringe_pump_acfa_attack`, `syringePump_oat_attack`, `TOCTOU_attack1`–`TOCTOU_attack5`).
- **Data Meaning**: Records ACFA's received control-flow edges `(src_addr, dst_addr)`, verifier acceptance/rejection messages, and failure modes reported in Table IV of the paper (e.g., valid detection of `(0xe10a, 0xe06c)` on `ACFA_demo_attack`, incomplete termination on `syringePump_oat_attack` / `TOCTOU_attack1`–`2`, and false-positive branch mismatches on `syringe_pump_acfa_attack` and `TOCTOU_attack3`–`5`).

### 3. `Measurement/CF_mearsure/` & `Measurement/TOCTOU_measure/TOCTOU{1..5}/`
- **`*_CF_data.txt` / `*_CF.txt`**:
  - **Purpose**: Expected benign control-flow digest sequence stored on the verifier.
  - **Data Format & Meaning**: One line per indirect control-flow event, e.g., `517EAAD6 T`:
    - `517EAAD6`: 32-bit hexadecimal cumulative address-key-guided XOR measurement (`address_xor = key XOR iTarget XOR prev_cfm`).
    - `T`: UART message frame terminator.
- **`*_TOCTOU_data.txt` / `*_count.txt`**:
  - **Purpose**: Expected benign cumulative memory-write count ranges bound to each control-flow event.
  - **Data Format & Meaning**: One line per indirect control-flow event, e.g., `129--129`:
    - `<min>--<max>`: Closed decimal interval `[min, max]` of valid cumulative memory-write counts (`R8`) at that control-flow event.

### 4. `Measurement/TOCTOU_measure/TOCTOU_inplace_{auth,mmio}/`
- **`*_write_addr_ranges.json`**:
  - The JSON gives the entries of the table for the board comparison. Each `site_ranges` key is a hexadecimal return PC. The value contains `site_ret_pc` and closed decimal interval pairs in `ranges`. `global_ranges` lists the global ranges used when an instruction has no matching row. `source` identifies the linked table.
  - The authentication case has six write instructions, nine ranges for these instructions and 13 global ranges. The MMIO case has four write instructions, six ranges for these instructions and 11 global ranges. Both images per case were checked against the table with the appropriate enable flag. The separate symbolic example has its own layout.
- **`*_write_addr_table.c`**:
  - **Purpose**: Auto-generated `.tcm:rodata` C lookup table (`cada_site_write_ranges[]`, `cada_global_write_ranges[]`) compiled directly into the TCM when `-DCADA_WRITE_RANGE_ENABLED=1u` is set.

### 5. `Evaluation/CF_runtime/` & `Evaluation/TOCTOU_runtime/TOCTOU{1..5}_attack/`
- **`*.txt` runtime evidence files** (`ACFA_demo_attack_data.txt`, `syringe_pump_acfa_attack_data.txt`, `syringe_pump_oat_attack_data.txt`, `TOCTOU1.txt`, `TOCTOU{2..5}_attack_count_data.txt`):
  - These archived examples belong to Table IV. In demo, ACFA pump and OAT pump order, all 5, 30 and 98 digests match the corresponding references. Counts are outside the corresponding ranges at 3, 28 and 94 event positions. Table V uses separate observations. Its TOCTOU sessions exclude the five archived serial examples.
  - **Data Format & Meaning**: One line per indirect control-flow event, e.g., `517EAAD6 0083 T`:
    - Field 1 (`517EAAD6`): Runtime 32-bit hex control-flow digest (`address_xor`).
    - Field 2 (`0083`): Runtime 16-bit hex cumulative memory-write count (`R8`, here `0x0083 = 131`, exceeding benign `129--129`).
    - Field 3 (`T`): Frame delimiter.
- **`cfa_s2_quantitative_metrics.json`, `cfa_s2_decisions.csv`, & `cfa_hw_parity.csv`**:
  - Each of three programs supplies 200 benign and 200 positive sequences constructed from compiled addresses. The 1,200 distinct sequences yield 1,197 different `(app, cfm)` pairs. Benign digests form the references. Three positive sequences share a cumulative 32-bit XOR digest with a benign sequence of the same length (one demo, two OAT). The counts are TP/FN/TN/FP = 597/3/600/0. Recall is 99.50% (95% Wilson interval 98.54%–99.83%). The model establishes neither dynamic reachability nor the effect of adding write counts to these three cases.
  - The separate DFA-off board series uses three `-O0` images and six reference runs. The OAT test copy reduces its delay setting from 100 to 5 and its loop count from 62 to 12. Before execution, predefined static criteria excluded 108 of the 140 in-application candidates. Of the 32 registered in-application cases, 30 returned with a digest outside the reference set and two stopped early. Fifteen additional boundary cases stopped early. The completion and digest rule detected 47/47 (92.44%–100%). The digest-only result conditional on returning is 30/30 (88.65%–100%).
  - In `cfa_hw_parity.csv`, `hw_decision` requires a return and a recognized digest for acceptance. `parity_match` compares the decision with the label. The 77 records include the 60 returns. All 30 normal runs were accepted (0/30, upper bound 11.35%). Excluding three program–input pairs reused from the references leaves 0/27 (upper bound 12.46%). These 27 cover 18 distinct byte strings and one benign digest per program. The JSON reports this subset separately. The board and model samples have no one-to-one pairing.

### 6. `Evaluation/TOCTOU_runtime/TOCTOU_inplace_{auth,mmio}_attack/`, `toctou_s2_sessions.csv` & `toctou_s2_quantitative_metrics.json`
- **`*_hardware_evidence.json`**:
  - This separate two-program example predates the Table V cohorts. A Full CADA build pair compares the same linked intervals with checking disabled and enabled. The archive preserves the first benign pair and the positive pair per case. For the benign examples, the authentication cost changes from 4,864 to 6,203 cycles (+27.53%) and the MMIO cost from 3,669 to 4,458 (+21.50%). Each value is one observation.
  - `write_range_disabled` and `write_range_enabled` contain status, cycles, count and endpoint. `overhead_ablation` reports the benign difference and `hardware_assertions` records the checks.
- **`*_e2e_evidence.json`**:
  - The symbolic examples retain their own program layout. Use their decisions and count comparisons within that experiment. The hardware files use separate linked tables.
- **`toctou_s2_sessions.csv` & `toctou_s2_quantitative_metrics.json`**:
  - Read `category` before computing rates. The 215 rows comprise 115 primary sessions and 100 separate `heldout_benign` cases. `hw_status`, `hw_end_pc` and `hw_r8` refer to WR-on. The two decision columns compare counts alone with counts plus the address check. `detail` identifies paired WR-off observations or the absence of that setting. The top-level rule metrics refer to the 115 primary sessions only.
  - Ten Full CADA in-place programs at `-O0` provide 50 positive and 50 normal pairs. The count rule detects 0/50, with undefined precision and F1 of zero. WR-on detects 50/50. Five DFA-off S2 programs at `-O3` add ten normal and five positive cases with WR-on only. Both rules detect those five from the same counts. The primary totals are TP/FN/TN/FP = 5/50/60/0 and 55/0/60/0. The 60 normal cases contributed to the reference ranges. The primary archive retains session tables without complete per-run debugger logs.
  - After the count ranges were frozen, each in-place program used ten additional normal tuples disjoint from the five reference tuples. The same ten tuples recur across programs. Each mode accepted 100/100 (two-sided 95% Wilson FPR interval 0%–3.70%). These are 100 paired cases with 200 complete observations. Within each program the benign digest and count stayed constant. The total rose from 655,564 to 883,551 cycles (+34.78%). The median paired increase was 33.70%. The `heldout` object separates this study from the primary scores. Its TPR is undefined.
