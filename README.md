# CADA Datasets

This repository provides research data for **CADA**, including formal models, implementation checks, reference databases, recorded evidence and controlled benchmark results. Each experiment has its own population and build settings.

## Repository Tree

```text
CADA-datasets/
├── Attack-development/                           # Proof-of-concept CFA, TOCTOU, and DFA attack C programs (12 files)
├── Formal-Verification-for-Security-Properties/  # Security appendix (P1–P6), models and full_CADA evidence
├── Measurement-of-DFA-off-CADA-and-ACFA/         # DFA-off CADA offline DBs, runtime evidence, quantitative metrics, and ACFA logs
├── Measurement-of-the-full-CADA/                 # full CADA offline DBs, S1 scalability, fuzzing calibration, DFA/parity & S4/S5 benchmarks
├── figure_3_to_7_measurements.csv
├── dfa_sample_labels.csv
├── dfa_paired_log_digests.csv
└── README.md                                     # This top-level guide
```

## Directory Overview

| Directory | Contents & Purpose | Detailed Guide |
|---|---|---|
| [`Attack-development/`](./Attack-development/) | The 12 C files include the eight S2 cases in Table II (three control-flow and five TOCTOU update cases), two short S5 data-flow programs and two additional in-place examples. The two examples are outside the eight S2 cases. | [`Attack-development/README.md`](./Attack-development/README.md) |
| [`Formal-Verification-for-Security-Properties/`](./Formal-Verification-for-Security-Properties/) | The online appendix covers P1–P6 and side-channel considerations. The artifacts cover P1–P4 (20 successful LTL checks covering 17 distinct formulas), the original P5 model (44 functions, 1,112/1,112 WP goals) and whole-TCM implementation evidence for `full_CADA` (62 C definitions, 1,559/1,559 WP goals, 126 assembly queries, SHA output checks and four linked builds with 72 simulator checkpoints each). | [Security Analysis and Verification](./Formal-Verification-for-Security-Properties/README.md#security-analysis-and-verification) · [Inventory and reproduction](./Formal-Verification-for-Security-Properties/README.md#complete-file-inventory) |
| [DFA-off and ACFA](./Measurement-of-DFA-off-CADA-and-ACFA/) | Archived examples, eight ACFA logs, CFA model and board records, TOCTOU sessions, and the in-place Full comparison. | [Measurement guide](./Measurement-of-DFA-off-CADA-and-ACFA/README.md) |
| [Full CADA](./Measurement-of-the-full-CADA/) | Offline measurements, S1 exploration statistics, calibration, host DFA decisions, paired board checks, controlled S4/S5 measurements and microbenchmarks. | [Measurement guide](./Measurement-of-the-full-CADA/README.md) |

## Recomputing the plotted values and Table V

### Figure measurements

[Figure measurements](figure_3_to_7_measurements.csv) contains one row per plotted cell. Use `figure`, `row` and `column` as the key. The row and column numbers start at 1. The labels in `application` and `configuration` describe the axes and series. Use `value` for the plotted height.

|Figure|Rows × columns|Values and scope|
|---|---|---|
|3|7 × 7|S1 timing with three early-stop cells.|
|4|7 × 4|S1 application sizes. The original column uses object sections.|
|5|11 × 3|Eight S2 programs and three S3 programs. Four pump timing cells end early. ACFA is a separate reference.|
|6|11 × 2|ACFA reference totals and DFA-off application sections.|
|7a|5 × 4|Two S5 DFA programs and three comparison workloads. The latter use Original-large.|
|7b|5 × 3|The two uninstrumented DFA builds use ELF sections. The remaining entries use standalone HEX payloads.|

- For `unit=ms_1MHz` split `cycles_samples` on spaces. Check the number of integers against `repeats` and their sum against `cycles_total`. Divide the sum by `1000 × repeats`, then round once to three decimal places with ties rounded up. For example, 1,697 cycles correspond to 1.697 ms. This conversion is a 1 MHz equivalent even when the application changes the clock. The 11 Basys 3 times use `unit=ms` and retain the ACFA reference values.
- Timing fields identify the start and intended end markers, the observed end PC and the recorded status. All trials within a row have the same status and end PC. The seven `early_stop=1` cells report time to the stop. Exclude these from comparisons of completion times. Reaching `cada_exit` for the five update cases means reaching its entry. Blank timing fields on reference or size rows indicate unavailable or inapplicable observations.
- Use `record_id` to recognize reuse. Six timing and three size cells for Geiger, Mouse and GPS in S3 reuse S1. The 167 cells have 158 different record IDs. Across the timing cells, 342 recorded cycle values reduce to 324 observations after accounting for reuse.
- In byte rows (`unit=B`), `object_code_ro` is original object text plus read-only data. `linked_app_code_ro` covers the linked application code and read-only sections. It excludes initialized data, the resident TCM and separate helper sections. For S2 the OAT pump and the fourth update case have an additional 1,526 and 152 bytes of helper text, respectively. `elf_code_ro_data_without_vector` includes initialized data and excludes the two-byte reset vector. `ihex_payload` counts data bytes in standalone Intel HEX records. `reference_with_trusted_code` includes the trusted ACFA code.
- `build_type` identifies the object being measured. `build_sha256` hashes the corresponding file where available. `digest_source=file` covers 108 cells with file checks. `recorded` covers the three Original-large timing ELF and three HEX digests taken from baseline records. `unavailable` leaves the hash empty for the 22 ACFA values and 31 S1/S3 size cells. Do not substitute the timing image hash for a size build.

### Table V data-flow records

Join [sample labels](dfa_sample_labels.csv) to [host decisions](Measurement-of-the-full-CADA/Evaluation/DF_runtime/cada_detection_results.csv) using both `program` and `sample_id`. There are 4,000 unique keys. Treat `malicious` as positive and `reject` as detection. Each program contributes 1,000 detected positives and 1,000 accepted benign records. The [reason counts](Measurement-of-the-full-CADA/Evaluation/DF_runtime/dfa_quantitative_metrics.json) were reconstructed from the archived host evaluation. Several checks can fail on the same record.

Join [paired log digests](dfa_paired_log_digests.csv) to [paired decisions](Measurement-of-the-full-CADA/Evaluation/DF_runtime/cada_hw_parity.csv) on the same two columns. The 100 keys are a subset of the host keys. Compare `hw_word_count` and `model_word_count` with `hw_dfi_word_count` and `sim_r5_count`. Each side sums to 1,243 words. For each side, serialize the ordered unsigned 16-bit words in little-endian order without a header, count, delimiter or padding. Compute SHA-256 on that byte string and encode the digest as lowercase hexadecimal. All 100 digest pairs match. The digest table supports equality checks without exposing individual memory-read values. A reader needs the original arrays to repeat the word-by-word comparison. The control-flow and TOCTOU cohorts have separate definitions below.

## Which results apply to which build

- The [P5 manifests](./Formal-Verification-for-Security-Properties/p5/) bind the Full source inputs and the proof artifacts. Use the matching `CADA_code/full_CADA` tree. Both ablations share implementation changes but have separate object inventories.
- [Controlled benchmarks](./Measurement-of-the-full-CADA/Evaluation/Controlled_Benchmarks/) use the updated CADA layout for the three S4 workloads, the three main S5 comparison workloads and the microbenchmarks. Verify&Revive, DIALED and Tiny-CFA values are independently recorded references. The synthetic tables in the microbenchmarks isolate lookup costs.
- Table IV uses the archived S2 text examples and ACFA logs. In the first three DFA-off cases the control-flow digests agree with the references and the associated write counts reveal differences. The five archived update traces are excluded from Table V.
- In Table V the [CFA model](Measurement-of-DFA-off-CADA-and-ACFA/Evaluation/CF_runtime/cfa_s2_decisions.csv) contains 1,200 constructed address sequences. Group by program and digest to find three cross-class collisions (597/600 positives detected). This model uses the benign sequences as references and has no paired write counts for the three misses. The [board series](Measurement-of-DFA-off-CADA-and-ACFA/Evaluation/CF_runtime/cfa_hw_parity.csv) checks completion and digest against the labels, with 47/47 detections and 0/30 false positives. Restricting the sample to returns gives 30/30 detections from digests alone.
- Split the [TOCTOU sessions](Measurement-of-DFA-off-CADA-and-ACFA/Evaluation/TOCTOU_runtime/toctou_s2_sessions.csv) by `category` before scoring. The 115 primary sessions give 5/55 detections for counts alone and 55/55 for counts and addresses. The 60 benign cases contributed to the reference ranges. In the separate `heldout_benign` group each setting accepts all 100 program–input pairs (95% Wilson FPR interval 0%–3.70%). The same ten input tuples recur across ten programs. See the [cohort definitions](Measurement-of-DFA-off-CADA-and-ACFA/README.md) for the WR-on-only S2 cases.
- [Table VI](Measurement-of-the-full-CADA/Measurement/Fuzz_Calibration/fuzz_fpr_calibration_report.md) summarizes host checks on MSP430F5529 observations. Each program contributes 300 normal calibration and 700 held-out traces. All eight sets of offline measurements yield 0/700 false positives after calibration. Each DF program also supplies 50 positive board traces, reused across the same three configurations. All six DF rows detect 50/50 before and after calibration. Geiger has no corresponding positive set. The published aggregates support rate and interval checks. Individual calibration records remain private.
- The illustration files, model references, hardware observations and performance binaries serve different purposes. Match each reference to its own image, algorithm and measurement endpoint. The main comparison covers three S4 and three S5 workloads. See the [S5 summary](./Measurement-of-the-full-CADA/Evaluation/Controlled_Benchmarks/controlled_comparison_s5.md) for the independent timing supplement.

### Selecting a verifier input

The companion verifier in each measurement directory implements the corresponding variant of `database_verify.py stream capture.bin reference.json T`. This mode takes a binary UART capture and an ordered `cada-evidence-v1` reference for one execution. The stream reference names the variant, aggregation algorithm and candidate paths for the selected pool. Use `U` for the second fixed pool or `R` for device selection. The collection below also includes independent text and `cada-verifier-db-v1` examples. Keep these formats separate.

For a new image, regenerate the reference events and confirm the linked store PCs. The current XOR build uses both halves of the previous state at every measured transfer, including indirect branches. Reusing historical digest values as expectations for a relinked image can yield invalid comparisons. Table V reports host DFA decisions and their paired board subset separately. It also separates the CFA model from the board series and the two TOCTOU rules from their held-out false-positive evaluation.

## Relationship Between `Measurement/` and `Evaluation/`

- `Measurement/` contains offline measurements for specific builds and the calibration and coverage summaries where applicable.
- `Evaluation/` contains individual records or summary statistics for the named experiments. CPU cycles, classifications and label agreement have different denominators.

## Common Data Format Reference

| Format / Suffix | Used In | Meaning of Each Line / Field |
|---|---|---|
| `*_CF.txt` / `*_CF_data.txt` | `Measurement/` | Each line `<8-hex-XOR> T` is the expected 32-bit control-flow measurement obtained by address-key-guided XOR (`address_xor`) at one indirect control-flow event. The trailing `T` is the UART frame delimiter. |
| `*_count.txt` / `*_TOCTOU_data.txt` | `Measurement/` | Each line `<min>--<max>` is the closed decimal interval of legitimate cumulative memory-write counts (`R8`) at the corresponding indirect control-flow event. |
| `*_DF.txt` | `Measurement/DF_measure/` | Grouped by `call-ret Path k: <entry>`, followed by one `<0xlo>--<0xhi>` closed interval per logged byte of memory-read values (`R5`) along that path. |
| `*_verifier_db.json` | `Measurement/DF_measure/` | Unified JSON verifier database (`cada-verifier-db-v1`) combining `r5_ranges` (per-PC valid `R5` intervals), `write_counts` (per-transfer valid `R8` intervals), `write_addr_ranges` (valid write address ranges for individual instructions and global ranges), and `calibration_history`. |
| `*_write_addr_ranges.json` / `*_write_addr_table.c` | `Measurement/TOCTOU_measure/` | One or more valid intervals per recorded return PC (`site_ret_pc`), global ranges for writes with no matching PC, and the generated `.tcm:rodata` C table linked into the TCM. |
| `Evaluation/*/*.txt` (CF/TOCTOU) | `Evaluation/{CF,TOCTOU}_runtime/` | Each line `<8-hex-XOR> <4-hex-R8> T` reports the runtime 32-bit control-flow digest (`address_xor`) and 16-bit hexadecimal memory-write count (`R8`) at one control-flow event. |
| `Evaluation/DF_runtime/DF_attack_*.txt` | `Evaluation/DF_runtime/` | Sequence of `<2-hex-byte> T` lines capturing runtime memory-read bytes logged by `DataReadLogging` (`R5`), terminated by `<8-hex-XOR> <4-hex-R8> T` reporting the control-flow digest and cumulative memory-write count (`R8`). |
| `*_quantitative_metrics.json`, `*.csv`, `*_hardware_results.json` | `Evaluation/` | Machine-readable statistical detection metrics (`tp`, `fn`, `tn`, `fp`, `tpr`, `fpr`, `f1`, 95% Wilson CI), sample decisions and board comparison records, and cycle-accurate MSP-EXP430F5529LP hardware measurements. |
