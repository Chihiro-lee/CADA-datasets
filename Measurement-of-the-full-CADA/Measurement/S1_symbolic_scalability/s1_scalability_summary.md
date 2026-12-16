# S1 symbolic execution coverage and scalability (Table III)

- The GPS record was remeasured using the current 45-byte input. The other six records belong to the original coverage study.
- For GPS both inputs are 45 bytes. KLEE uses Clang -O0 and DFS. It reported floating-point concretization. The MSP430 analysis uses the single-precision -O0 image, built with `CADA_OPTIMISATION=0 bash toolchain/symbolic_exe/build_s1.sh gps_spec` in the Full CADA directory. The seed initially orders branches. After 84.5% instruction coverage, the search prioritizes path completion within the same time budget. The two reported runs were separate on the same host. KLEE counts were exported from its final statistics database.
- The budget is 7,200 seconds per application and tool. This is a separate coverage experiment from the builds used for timing and write address analysis.

| Application | Non-empty LoC | LLVM Insns | MSP430 Insns | KLEE Paths (Comp / Unfin) | KLEE Path Completion (%) | KLEE Code (%) | KLEE Time (s) | KLEE MaxMem (MiB) | KLEE Inhibited Forks | Angr Paths (Comp / Unfin) | Angr Path Completion (%) | Angr Code (%) | Angr Time (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| syringePump_oat | 143 | 398 | 636 | 15 / 0 | 100.0 | 93.22 | 12.18 | 18.31 | 0 | 14 / 2 | 87.5 | 95.13 | 7223.25 |
| syringe_pump_acfa | 118 | 325 | 536 | 15 / 0 | 100.0 | 97.23 | 0.53 | 18.13 | 0 | 15 / 1 | 93.75 | 97.57 | 7205.79 |
| ultrasonic_sensor_acfa | 52 | 115 | 187 | 1 / 0 | 100.0 | 100.0 | 5.65 | 19.18 | 0 | 1 / 0 | 100.0 | 100.0 | 402.57 |
| temperature_sensor_acfa | 73 | 206 | 346 | 216 / 0 | 100.0 | 92.23 | 28.83 | 33.98 | 0 | 17 / 7 | 70.8333 | 91.91 | 7201.09 |
| geiger_spec | 70 | 162 | 675 | 3188280 / 0 | 100.0 | 100.0 | 193.3 | 17.74 | 0 | 29982 / 18 | 99.94 | 100.0 | 7200.85 |
| mouse_spec | 170 | 368 | 770 | 7030464 / 207 | 99.9971 | 84.24 | 7201.12 | 23.84 | 0 | 20514 / 959 | 95.5339 | 78.83 | 7207.65 |
| gps_spec | 360 | 979 | 3109 | 1105059 / 135 | 99.9878 | 90.7 | 7200.47 | 1256.61 | 0 | 4713 / 534 | 89.8228 | 86.94 | 7326.43 |

> **Interpretation.** The path completion rate divides the number of normal returns by the sum of normal returns and unfinished states. Angr excludes paths that end in a modeled control-flow error. Unexplored branches and inhibited forks limit what this rate can establish. Code coverage counts LLVM instructions for KLEE and MSP430 instructions for Angr. Elapsed time may include shutdown and reporting.
