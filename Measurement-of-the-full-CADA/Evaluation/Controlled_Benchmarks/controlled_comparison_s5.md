# S5 controlled comparison on the MSP-EXP430F5529LP

- CPU cycles are the primary metric. The temperature and ultrasonic applications change the clock settings. A 1 MHz conversion gives equivalent time only.
- In the three-workload comparison below, reference and CADA WR-off or TOCTOU-off builds use 10 repeats. WR-on uses five. Application Flash counts the standalone image. We report the resident TCM and the write address range table separately. Net table growth uses the 28-byte placeholder as its reference. WR-on enables the write address range check. WR-off disables it. Each site denotes a write instruction. In the notes, `R8` holds the memory-write count and `DFI` refers to the data input log. TOCTOU-off has no memory-write counter and DFA-off has no data input log.

- The reference interval starts inside the application at `dialed_op` and ends at `dialed_op_returned`. CADA starts at `cada_op_entry` before the outer call and ends at `cada_op_exit`. Separate log collection and remote transfer are outside these intervals.

| App | Scheme | Cycles Mean | Cycle Overhead vs Orig-large | App Image Flash (B) | Flash Overhead vs Orig-large | Repeats | Notes |
|---|---|---:|---:|---|---:|---:|---|
| syringe | original-large | 24,417,342 | +0.00% | 3,234 | +0.00% | 10 | DIALED baseline |
| syringe | tinycfa | 25,260,146 | +3.45% | 5,718 | +76.81% | 10 | DIALED baseline |
| syringe | dialed | 29,994,480 | +22.84% | 10,968 | +239.15% | 10 | DIALED baseline |
| syringe | CADA-DFA-off (WR-off) | 24,474,796.00 | +0.24% | 3,866 | +19.54% | 10 | R8=46, DFI=None |
| syringe | CADA-DFA-off (WR-on, 14 sites) | 24,483,199.00 | +0.27% | 3,866 (table 106 B / net +78 B) | +19.54% | 5 | R8=46, DFI=None |
| syringe | CADA-TOCTOU-off | 24,475,115.00 | +0.24% | 3,898 | +20.53% | 10 | R8=0, DFI=0x23ff6 |
| syringe | CADA-full (WR-off) | 24,475,476.00 | +0.24% | 4,006 | +23.87% | 10 | R8=46, DFI=0x23ff6 |
| syringe | CADA-full (WR-on, 14 sites) | 24,483,879.00 | +0.27% | 4,006 (table 106 B / net +78 B) | +23.87% | 5 | R8=46, DFI=0x23ff6 |
| temperature | original-large | 1,931,798 | +0.00% | 1,956 | +0.00% | 10 | DIALED baseline |
| temperature | tinycfa | 2,098,470 | +8.63% | 5,142 | +162.88% | 10 | DIALED baseline |
| temperature | dialed | 2,203,278 | +14.05% | 11,716 | +498.98% | 10 | DIALED baseline |
| temperature | CADA-DFA-off (WR-off) | 1,957,985.00 | +1.36% | 2,846 | +45.50% | 10 | R8=9, DFI=None |
| temperature | CADA-DFA-off (WR-on, 4 sites) | 1,958,932.00 | +1.40% | 2,846 (table 46 B / net +18 B) | +45.50% | 5 | R8=9, DFI=None |
| temperature | CADA-TOCTOU-off | 1,971,073.50 | +2.03% | 2,878 | +47.14% | 10 | R8=0, DFI=0x23fea |
| temperature | CADA-full (WR-off) | 1,971,336.70 | +2.05% | 2,986 | +52.66% | 10 | R8=9, DFI=0x23fea |
| temperature | CADA-full (WR-on, 4 sites) | 1,972,284.80 | +2.10% | 2,986 (table 46 B / net +18 B) | +52.66% | 5 | R8=9, DFI=0x23fea |
| ultrasonic | original-large | 1,932,738 | +0.00% | 2,048 | +0.00% | 10 | DIALED baseline |
| ultrasonic | tinycfa | 2,099,244 | +8.62% | 4,716 | +130.27% | 10 | DIALED baseline |
| ultrasonic | dialed | 2,203,497 | +14.01% | 9,908 | +383.79% | 10 | DIALED baseline |
| ultrasonic | CADA-DFA-off (WR-off) | 1,958,986.00 | +1.36% | 2,910 | +42.09% | 10 | R8=12, DFI=None |
| ultrasonic | CADA-DFA-off (WR-on, 4 sites) | 1,960,344.00 | +1.43% | 2,910 (table 46 B / net +18 B) | +42.09% | 5 | R8=12, DFI=None |
| ultrasonic | CADA-TOCTOU-off | 1,968,417.80 | +1.85% | 2,848 | +39.06% | 10 | R8=0, DFI=0x23ff0 |
| ultrasonic | CADA-full (WR-off) | 1,968,697.50 | +1.86% | 2,956 | +44.34% | 10 | R8=12, DFI=0x23ff0 |
| ultrasonic | CADA-full (WR-on, 4 sites) | 1,970,058.80 | +1.93% | 2,956 (table 46 B / net +18 B) | +44.34% | 5 | R8=12, DFI=0x23ff0 |

## Separate short DF timings on normal input

The two programs used the same five data bytes followed by a carriage return. Each cell is the arithmetic mean of 10 independent MSP430F5529 runs at `-O3`. All returned with the expected outputs.

| Program | DIALED | CADA TOCTOU-off | CADA Full WR-off | CADA Full WR-on |
|---|---:|---:|---:|---:|
| Global | 698 | 1,148 | 1,233 | 1,692 |
| Local | 1,645 | 3,205 | 3,496 | 5,600 |

The CPU counter ran from `dialed_op` to `dialed_op_returned` or from `main` to `cada_op_exit`. Both intervals include the return and exclude the outer call, initialization and evidence transfer. Each observation used a fresh debugger process and image load.

This comparison measures the DIALED software instrumentation and CADA on one normal input. It does not measure security equivalence, detection or Flash. It is separate from Fig. 7 and the three-workload comparison in Table IX.
