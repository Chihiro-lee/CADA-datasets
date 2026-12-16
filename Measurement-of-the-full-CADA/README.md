# Measurement and Evaluation of `full CADA`

**Version scope.** Table V retains the 4,000 DFA classifications and the corresponding 100 paired board and model records. We recomputed the missing reasons without changing any decision. Table VI uses a separate study of benign and positive board traces scored on the host. The text examples and default verifier databases describe separate layouts. The [Full P5 evidence](../Formal-Verification-for-Security-Properties/README.md#complete-file-inventory) covers its source manifest. The performance tables refer to separate timed images.

This directory contains the offline measurement databases, symbolic execution scalability data, and valid-input fuzzing calibration reports (`Measurement/`), together with the data input log, control-flow measurements and memory-write counts recorded at runtime, 4,000-sample quantitative detection results, 100 paired board and model records for the MSP-EXP430F5529LP, controlled S4/S5/microbenchmark comparisons (`Evaluation/`), and the offline verifier script (`database_verify.py`) supporting RQ1 and RQ2.

## Complete Directory & File Map

```text
Measurement-of-the-full-CADA/
├── database_verify.py                                 # Offline verifier CLI (cf, df [+optional count], unified JSON and stream modes)
├── Measurement/                                       # Offline verifier reference databases & offline analysis reports
│   ├── DF_measure/                                    # Offline CF, write-count, DF, and unified DBs for S5 DF benchmarks
│   │   ├── DF_attack_global_CF.txt
│   │   ├── DF_attack_global_count.txt
│   │   ├── DF_attack_global_DF.txt
│   │   ├── DF_attack_global_verifier_db.json
│   │   ├── DF_attack_local_CF.txt
│   │   ├── DF_attack_local_count.txt
│   │   ├── DF_attack_local_DF.txt
│   │   └── DF_attack_local_verifier_db.json
│   ├── Fuzz_Calibration/                              # Valid-input fuzzing & verifier-DB calibration across 3,000 inputs
│   │   ├── fuzz_fpr_calibration_report.json
│   │   └── fuzz_fpr_calibration_report.md
│   └── S1_symbolic_scalability/                       # 7,200 s KLEE & Angr scalability metrics across all 7 S1 apps
│       ├── s1_scalability_summary.json
│       └── s1_scalability_summary.md
└── Evaluation/                                        # Runtime evidence, quantitative detection & controlled HW benchmarks
    ├── DF_runtime/                                    # Runtime DF+CF+count logs, 4,000-sample stats & 100-sample HW parity
    │   ├── DF_attack_global.txt
    │   ├── DF_attack_local.txt
    │   ├── cada_detection_results.csv
    │   ├── dfa_quantitative_metrics.json
    │   ├── cada_hw_parity.csv
    │   └── cada_hw_parity_summary.json
    └── Controlled_Benchmarks/                         # Same-platform TI MSP-EXP430F5529LP S4, S5 & microbenchmark data
        ├── cada_s4_hardware_results.json
        ├── controlled_comparison_s4.md
        ├── cada_s5_hardware_results.json
        ├── controlled_comparison_s5.md
        ├── cada_s4_s5_write_range_on_hardware_results.json
        ├── cada_input_template.csv
        ├── cada_microbench_hardware_results.json
        └── cada_microbench_summary.md
```

## Detailed Explanation of Every File & Data Meaning

### 1. `database_verify.py`

For the current Full CADA image, `python3 database_verify.py stream capture.bin reference.json T` checks responses to successive evidence-send challenges against ordered `cada-evidence-v1` references for `full_CADA`. Use `T`, `U` or `R` to match the prover-start challenge. Obtain offline measurements for the exact linked image, algorithm and address-key set. The verifier checks each new data input log against the ranges for intervening memory reads. A repeated position has an empty data input log. The text files and unified JSON exports below describe separate collections. They cannot be substituted directly for event references.

- **Purpose**: Verifier for text records, unified JSON and successive UART responses.
- **Usage**:
  - **CF + DF (+ optional memory-write count for TOCTOU detection) text mode**:
    ```bash
    python3 database_verify.py df <runtime.txt> <CF.txt> <DF.txt> [count.txt]
    ```
    Example (validates the control-flow measurement, every byte of the data input log (`R5`) and the cumulative memory-write count (`R8`)):
    ```bash
    python3 database_verify.py df Evaluation/DF_runtime/DF_attack_local.txt Measurement/DF_measure/DF_attack_local_CF.txt Measurement/DF_measure/DF_attack_local_DF.txt Measurement/DF_measure/DF_attack_local_count.txt
    ```
  - **CF + TOCTOU text mode**: `python3 database_verify.py cf <runtime.txt> <CF.txt> <count.txt>`
  - **Unified JSON mode**: `python3 database_verify.py unified <trace.json> <verifier_db.json>`

### 2. `Measurement/DF_measure/`
- **`DF_attack_{global,local}_CF.txt`**:
  - **Purpose**: Expected benign 32-bit control-flow XOR digest (`address_xor`) at the indirect control-flow event (`517EAAA0 T` for `DF_attack_global`; `517EA980 T` for `DF_attack_local`).
- **`DF_attack_{global,local}_count.txt`**:
  - **Purpose**: Expected benign cumulative memory-write count (`R8`) closed decimal interval (`<min>--<max>`), matching `Measurement-of-DFA-off-CADA-and-ACFA` format: `1--6` for `DF_attack_global` and `11--16` for `DF_attack_local` (across all valid 0–5 byte inputs before `'\r'`).
- **`DF_attack_{global,local}_DF.txt`**:
  - **Purpose**: Expected benign byte-wise memory-read value intervals (`R5`) collected by `DataReadLogging`.
  - **Data Format & Meaning**: Header `call-ret Path 1: main` followed by one `<0xlo>--<0xhi>` closed hex interval per logged byte (12 bytes for `DF_attack_global`: high/low bytes of the 6 `user_input` reads `0x01..0x05, 0x0d`; 38 bytes for `DF_attack_local`: `user_input` + `settings` reads followed by 8 reads of `local[0..7]`, each `0x0002--0x0002`).
- **`DF_attack_{global,local}_verifier_db.json`**:
  - **Purpose**: Unified offline verifier database (`schema: "cada-verifier-db-v1"`) exported by `export_verifier_db.py` for `database_verify.py unified`, generated from the default `-O3` TCM-linked binary layout of `DF_attack_global.c` and `DF_attack_local.c`. (Note: standalone 4,000-sample batch evaluation scripts that compile with `-fno-aggressive-loop-optimizations -fno-toplevel-reorder -fno-zero-initialized-in-bss` derive their own layout-matched `verifier_db.json` for that specific binary.)
  - **Key Fields**:
    - `r5_ranges`: Per-PC valid `R5` value intervals (`type`, `min`, `max`, `source`, `addressing`).
    - `write_counts`: Map from indirect-transfer PC to valid `[min, max]` cumulative memory-write count ranges (`R8`) (`[[1, 6]]` and `[[11, 16]]`).
    - `write_addr_ranges`: `site_ranges` (per `site_ret_pc` valid `[lo, hi]` store addresses) and `global_ranges` (merged global write address ranges), with all protected regions filtered out.
    - `calibration_history`: Log of any intervals relaxed during valid-input fuzzing calibration.

### 3. `Measurement/Fuzz_Calibration/`
- **`fuzz_fpr_calibration_report.json` & `fuzz_fpr_calibration_report.md`**:
  - For Table VI we collected 3,048 benign runs on the MSP430F5529 with Full CADA and the write address range check disabled on the board (WR-off). Seed `20261210` defines 300 calibration records and 700 distinct held-out records per program. The host compares the same traces against each set of offline measurements before and after calibration.
  - Geiger uses symbolic execution or the first two calibration traces. Each DF program uses symbolic execution, 24 additional boundary records or the first four of these. The two programs share inputs. The 24 records have 21 distinct effective prefixes. The first four have the same empty prefix. Each DF program has 60 calibration and 140 held-out prefixes at each length from one to five bytes. No prefix crosses the three groups.
  - Read and write analyses each had a 60 s budget. After board acquisition we analyzed the two measured DF binaries using only the input format, with one to five bytes before the first carriage return and zero padding to 11 bytes. The predicted write counts of 2–6 and 12–16 matched the global and local observations, respectively. The held-out minima and maxima matched the symbolic bounds for all logged read instructions (2 global, 11 local). The write address sets also matched for all observed write instructions (2 global, 12 local). Both symbolic sets gave 0/700 false positives before and after calibration, with no adjustments.
  - All eight configurations yielded 0/700 false positives after calibration (95% Wilson upper endpoint 0.55%). For each DF program we collected 50 additional positive traces on the same image and scored them on the host against all three initial and frozen sets of offline measurements. All six rows gave 50/50 before and after calibration (92.87%–100%). No positive entered calibration. The six rows reuse 100 executions. Each program shares 25 case IDs with the Table V board subset but has fresh observations. Geiger has no corresponding positive set.
  - The JSON separates the 3,048 benign runs from `additional_positive_board_records`. The 8,000 benign and 300 positive before/after comparisons reuse traces within each program. Rates and Wilson endpoints are fractions. The [Markdown report](Measurement/Fuzz_Calibration/fuzz_fpr_calibration_report.md) presents percentages. Both files contain aggregates only.

### 4. `Measurement/S1_symbolic_scalability/`
- **`s1_scalability_summary.json` & `s1_scalability_summary.md`**:
  - The separate S1 coverage study uses a 7,200-second budget per application and tool (Table III). The path completion rate divides normal returns by the sum of normal returns and unfinished states. Angr excludes paths that end in a modeled control-flow error. Suppressed forks can limit exploration even at full path completion. Code coverage counts LLVM instructions for KLEE and MSP430 instructions for Angr.
  - **Key Fields**: `source_nonempty_loc`, `llvm_icount`, `angr_app_instructions`, shared per-tool fields (`completed_paths`, `unfinished_states`, `frontier_exhausted`, `path_pct_exact`—highlighting `mouse_spec` at `99.9971%` with 207 unfinished states—`code_pct`, and `elapsed_sec`), plus KLEE-specific fields `max_mem_mib` and `inhibited_forks`. The GPS row uses separate 45-byte runs with `-O0` for both tools. The JSON distinguishes this measurement from the other six applications.

### 5. `Evaluation/DF_runtime/`
- **`DF_attack_global.txt` & `DF_attack_local.txt`**:
  - **Purpose**: Runtime attestation evidence captured on physical TI MSP-EXP430F5529LP hardware under the 11-byte overflow attack input (`{0x01..0x09, 0x10, '\r'}`).
  - **Data Format & Meaning**:
    - Leading `<2-hex-byte> T` lines: Big-endian 16-bit words (2 lines per logged `R5` value) dumped from the data input log in upper Flash (`0x024000` downward). In `DF_attack_global.txt` (22 byte lines), extra out-of-range reads `0x06..0x10` appear beyond the benign 12 bytes; in `DF_attack_local.txt` (58 byte lines), lines 43–58 directly show `local[0..4]` corrupted from `0x02` to `0x06, 0x07, 0x08, 0x09, 0x10`.
    - Final line (`517EAAA0 000B T` / `517EA980 0015 T`): 32-bit hex control-flow digest (`address_xor`) + 16-bit hex cumulative memory-write count (`R8`: `0x000B = 11` vs. benign `1–6`; `0x0015 = 21` vs. benign `11–16`) + `T` delimiter.
- **`cada_detection_results.csv` & `dfa_quantitative_metrics.json`**:
  - The CSV projects the host results onto `program`, `sample_id` and `cada_decision`. Each program has 1,000 benign and 1,000 positive records. The two groups together give TP/FN/TN/FP of 2,000/0/2,000/0. The two-sided 95% Wilson intervals are 99.81%–100% for TPR and 0%–0.19% for FPR. The per-program JSON includes the build flags.
  - The original host export left the reason fields empty. We reconstructed the reasons for all 2,000 rejections using the archived evaluation. `rejection_reasons` groups records by exact combination. `records_by_violation_kind` overlaps, and `events_by_violation_kind` counts individual events. Both programs have 1,000 rejected cases involving write counts and addresses. In the local program all 1,000 also involve read values. These counts cannot isolate the effect of the read check. The board subset has its own reason field.
- **`cada_hw_parity.csv` & `cada_hw_parity_summary.json`**:
  - The 100 WR-off board observations (25 benign and 25 positive per DF program) match a subset of the 4,000 host IDs. They serve as paired checks. They add no independent rows to the host confusion matrix.
  - All 100 memory-write counts, data input log lengths and decisions agree with the paired model. The host evaluates the board observations in `hw_decision`. All 100 decisions also match the corresponding host sample IDs. During the audit, all 1,243 recorded log words matched across the paired arrays. The [paired length and digest table](../dfa_paired_log_digests.csv) uses the same keys. The [serialization rule](../README.md#table-v-data-flow-records) describes the two SHA-256 columns. The underlying sequences remain outside this collection.

### 6. `Evaluation/Controlled_Benchmarks/`
The [plot data](../figure_3_to_7_measurements.csv) also include S1 and both short S5 programs. CPU cycles are the primary unit. Dividing by 1,000 yields milliseconds at a reference frequency of 1 MHz. The temperature and ultrasonic programs can change the clock. The protected table and the application image have separate Flash costs.

- [S4](Evaluation/Controlled_Benchmarks/controlled_comparison_s4.md) compares three ports with recorded Verify&Revive values. `cada_s4_hardware_results.json` contains 12 WR-off configurations with five runs each, covering two variants and two optimization levels. The measured interval is `s4_main` through `s4_main_done`. `offline_flash_bytes` sums application code and read-only data in that timing ELF. The storage program requires a Flash unlock unavailable to CADA applications. Ratios describe CPU cycles. The SμV isolation-only and Full Verify&Revive cycle counts differ by less than 0.04% on each of the three workloads. None performs persistent writes, so these ratios cannot isolate journaling or recovery costs.
- [S5](Evaluation/Controlled_Benchmarks/controlled_comparison_s5.md) compares three applications in its main section with the original-large, Tiny-CFA and DIALED reference builds. `cada_s5_hardware_results.json` holds nine CADA configurations with ten runs each. `cada_input_template.csv` contains the resulting measurements. `flash_total_bytes` is the size of the standalone image checked against Intel HEX. Its definition differs from S4.
- `cada_s4_s5_write_range_on_hardware_results.json` contains CADA WR-on results for S4 and the three main S5 workloads, with five runs per configuration. The write address range tables belong to the TCM. Multiple interval rows can share the same return PC. They use six bytes per range for an individual write instruction, four bytes per global range and six bytes for flags and counts. Net growth is relative to the 28-byte placeholder. The empty `S5_DF` field excludes the two short DF workloads from this controlled subset. They have separate timing and size measurements in Fig. 7. The independent timing supplement appears only in the S5 summary.
- [Microbenchmarks](Evaluation/Controlled_Benchmarks/cada_microbench_summary.md) and `cada_microbench_hardware_results.json` contain 27 intervals with five repetitions each. Marker results subtract one empty-marker cycle. The second interval starts at the application-side `DINT` and ends when the return transfer completes after the status register is restored. GIE was set at both endpoints. The XOR and SHA-256 measurements used WR-off. The synthetic table scans used WR-on. For the measured interval lengths and clock conversions, see the accompanying summary. These individual measurements exclude UART transfer and Flash log reclamation. The complete request latency depends on the number of values sent and the segments erased.
