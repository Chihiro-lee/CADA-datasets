# S4 controlled comparison on the MSP-EXP430F5529LP

- Verify&Revive uses three runs per configuration with `-Os` and nominal 7.3728 MHz. CADA uses five per configuration at each of `-Os` and `-O3`. Both measure CPU cycles from `s4_main` to `s4_main_done`, before result capture and the epilogue. The ports have different compiler and linker settings.
- Application Flash sums application code and read-only data in the timing ELF. Protected TCM code and data are excluded. The write address range table occupies TCM space. WR-on enables the table check and WR-off disables it. A site denotes a write instruction. Multiple rows can give valid intervals for the same return PC. The net change is relative to the 28-byte placeholder. The storage workload requires a Flash unlock that CADA applications may not perform. The port with a controlled storage service has no matched CADA timing.
- These three workloads do not exercise persistent storage. Nearly all the cycles measured with Full Verify&Revive were already present with SμV isolation alone. Their ratios to CADA do not isolate the cost of journaling or recovery.

| App | System / Variant | Opt | Cycles Mean | Cycle Ratio vs V&R Native | Cycle Ratio (V&R Full / System) | App Flash (B) |
|---|---|---|---:|---:|---:|---|
| eval-crypto | V&R Native (n=3) | -Os | 15,109 | 1.00x | 669.68x | 908 |
| eval-crypto | V&R SuV-only (n=3) | -Os | 10,121,776 | 669.92x | 1.00x | 1,848 (+4,488 VRI) |
| eval-crypto | V&R Full (n=3) | -Os | 10,118,256 | 669.68x | 1.00x | 1,848 (+4,488 VRI) |
| eval-crypto | CADA-DFA-off (WR-off, n=5) | -Os | 61,636.00 | 4.08x | 164.16x | 1,645 |
| eval-crypto | CADA-DFA-off (WR-on, 37 sites, 80 entries, n=5) | -Os | 142,282.00 | 9.42x | 71.11x | 1,645 (table 502 B / net +474 B) |
| eval-crypto | CADA-DFA-off (WR-off, n=5) | -O3 | 60,958.00 | 4.03x | 165.99x | 1,677 |
| eval-crypto | CADA-DFA-off (WR-on, 37 sites, 79 entries, n=5) | -O3 | 139,707.00 | 9.25x | 72.42x | 1,677 (table 496 B / net +468 B) |
| eval-crypto | CADA-full (WR-off, n=5) | -Os | 85,572.00 | 5.66x | 118.24x | 1,743 |
| eval-crypto | CADA-full (WR-on, 37 sites, 80 entries, n=5) | -Os | 166,218.00 | 11.00x | 60.87x | 1,743 (table 502 B / net +474 B) |
| eval-crypto | CADA-full (WR-off, n=5) | -O3 | 73,606.00 | 4.87x | 137.47x | 1,803 |
| eval-crypto | CADA-full (WR-on, 37 sites, 79 entries, n=5) | -O3 | 152,355.00 | 10.08x | 66.41x | 1,803 (table 496 B / net +468 B) |
| eval-crypto-ptr | V&R Native (n=3) | -Os | 15,125 | 1.00x | 669.43x | 930 |
| eval-crypto-ptr | V&R SuV-only (n=3) | -Os | 10,128,582 | 669.66x | 1.00x | 1,890 (+4,546 VRI) |
| eval-crypto-ptr | V&R Full (n=3) | -Os | 10,125,058 | 669.43x | 1.00x | 1,890 (+4,546 VRI) |
| eval-crypto-ptr | CADA-DFA-off (WR-off, n=5) | -Os | 61,645.00 | 4.08x | 164.25x | 1,651 |
| eval-crypto-ptr | CADA-DFA-off (WR-on, 37 sites, 80 entries, n=5) | -Os | 142,291.00 | 9.41x | 71.16x | 1,651 (table 502 B / net +474 B) |
| eval-crypto-ptr | CADA-DFA-off (WR-off, n=5) | -O3 | 60,967.00 | 4.03x | 166.07x | 1,683 |
| eval-crypto-ptr | CADA-DFA-off (WR-on, 37 sites, 79 entries, n=5) | -O3 | 139,716.00 | 9.24x | 72.47x | 1,683 (table 496 B / net +468 B) |
| eval-crypto-ptr | CADA-full (WR-off, n=5) | -Os | 85,586.40 | 5.66x | 118.30x | 1,749 |
| eval-crypto-ptr | CADA-full (WR-on, 37 sites, 80 entries, n=5) | -Os | 166,227.00 | 10.99x | 60.91x | 1,749 (table 502 B / net +474 B) |
| eval-crypto-ptr | CADA-full (WR-off, n=5) | -O3 | 73,615.00 | 4.87x | 137.54x | 1,809 |
| eval-crypto-ptr | CADA-full (WR-on, 37 sites, 79 entries, n=5) | -O3 | 152,364.00 | 10.07x | 66.45x | 1,809 (table 496 B / net +468 B) |
| eval-sensor | V&R Native (n=3) | -Os | 8,930 | 1.00x | 580.23x | 436 |
| eval-sensor | V&R SuV-only (n=3) | -Os | 5,183,286 | 580.44x | 1.00x | 806 (+3,446 VRI) |
| eval-sensor | V&R Full (n=3) | -Os | 5,181,466 | 580.23x | 1.00x | 806 (+3,446 VRI) |
| eval-sensor | CADA-DFA-off (WR-off, n=5) | -Os | 44,691.00 | 5.00x | 115.94x | 829 |
| eval-sensor | CADA-DFA-off (WR-on, 11 sites, 11 entries, n=5) | -Os | 55,860.00 | 6.26x | 92.76x | 829 (table 88 B / net +60 B) |
| eval-sensor | CADA-DFA-off (WR-off, n=5) | -O3 | 44,776.00 | 5.01x | 115.72x | 851 |
| eval-sensor | CADA-DFA-off (WR-on, 11 sites, 11 entries, n=5) | -O3 | 55,945.00 | 6.26x | 92.62x | 851 (table 88 B / net +60 B) |
| eval-sensor | CADA-full (WR-off, n=5) | -Os | 54,075.00 | 6.06x | 95.82x | 843 |
| eval-sensor | CADA-full (WR-on, 11 sites, 11 entries, n=5) | -Os | 65,244.00 | 7.31x | 79.42x | 843 (table 88 B / net +60 B) |
| eval-sensor | CADA-full (WR-off, n=5) | -O3 | 54,160.00 | 6.06x | 95.67x | 879 |
| eval-sensor | CADA-full (WR-on, 11 sites, 11 entries, n=5) | -O3 | 65,329.00 | 7.32x | 79.31x | 879 (table 88 B / net +60 B) |
