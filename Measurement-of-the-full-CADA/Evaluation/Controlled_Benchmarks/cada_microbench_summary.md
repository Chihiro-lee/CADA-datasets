# CADA primitive costs on the MSP-EXP430F5529LP

- Each row uses five board repetitions. The marker cost subtracts the empty marker. The second interval starts at the application-side `DINT` and ends when the return transfer completes after the status register is restored. GIE was set at both endpoints. This measure does not establish ISR response time or a worst-case bound.
- The XOR and SHA-256 measurements used WR-off. With WR-on, the TCM scanned all rows of each synthetic table before checking the global ranges. The table size counts the ranges for individual instructions. A write instruction can have several valid ranges. The 16 MHz column divides cycles by 16 and rounds to the nearest 0.01 microsecond, with half values rounded up. Reference operations differ in scope.

| Primitive / Table Configuration | Marker-to-Marker Net Cycles | DINT-to-Transfer-Exit Cycles | @ 16 MHz | Notes / V&R Reference |
|---|---:|---:|---:|---|
| WriteCounting (basic memory bounds, WR-off) | 186 | 45 | 2.81 us | V&R M1 avg = 335,316 cyc |
| WriteCounting (WR-on, 1-entry synthetic fallback) | 244 | 103 | 6.44 us | Linear scan O(N) |
| WriteCounting (WR-on, 8-entry synthetic fallback) | 321 | 180 | 11.25 us | Linear scan O(N) |
| WriteCounting (WR-on, 14-entry synthetic fallback) | 387 | 246 | 15.38 us | Linear scan O(N) |
| WriteCounting (WR-on, 26-entry synthetic fallback) | 519 | 378 | 23.63 us | Linear scan O(N) |
| WriteCounting (WR-on, 37-entry synthetic fallback) | 640 | 499 | 31.19 us | Linear scan O(N) |
| WriteCounting (WR-on, 79-entry synthetic fallback) | 1102 | 961 | 60.06 us | Linear scan O(N) |
| WriteCounting (WR-on, 80-entry synthetic fallback) | 1113 | 972 | 60.75 us | Linear scan O(N) |
| XorCFevnt (single indirect call) | 376 | 185 | 11.56 us | Direct single-transfer |
| XorCFevnt (single return) | 390 | 198 | 12.38 us | Direct single-transfer (WR-off max) |
| DataReadLogging (one word written to the data input log in Flash) | 326 | 136 | 8.50 us | V&R M2 (256B NVM) = 791,361 cyc |
| HashCFevnt (single indirect call, SHA-256) | 63694 | 63503 | 3968.94 us | V&R M4a = 62,261,695 cyc |
| HashCFevnt (single return, SHA-256) | 63708 | 63516 | 3969.75 us | V&R M4a = 62,261,695 cyc |
