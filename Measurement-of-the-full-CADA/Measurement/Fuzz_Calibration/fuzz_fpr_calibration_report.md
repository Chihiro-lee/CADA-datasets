# Table VI. False positives and detection on board traces

We ran three programs on the MSP430F5529 with Full CADA and the write address range check disabled on the board (WR-off). The verifier checked the recorded memory-read values, memory-write counts and write addresses against the offline measurements before and after calibration. A rejected execution counts once even when it violates several constraints.

| Program | Initial offline measurements | Before | 95% Wilson interval | Rejected during calibration | Adjustments | After | 95% Wilson interval | TPR after calibration (95% Wilson interval) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| geiger_spec | Symbolic execution, up to 60 s each for reads and writes | 100.00% (700/700) | 99.45%–100.00% | 5/300 | 11 | 0.00% (0/700) | 0.00%–0.55% | N/A |
| geiger_spec | First 2 calibration traces | 100.00% (700/700) | 99.45%–100.00% | 6/300 | 37 | 0.00% (0/700) | 0.00%–0.55% | N/A |
| DF_attack_global | Symbolic execution, up to 60 s each for reads and writes | 0.00% (0/700) | 0.00%–0.55% | 0/300 | 0 | 0.00% (0/700) | 0.00%–0.55% | 50/50 (92.87%–100.00%) |
| DF_attack_global | 24 boundary records | 0.00% (0/700) | 0.00%–0.55% | 0/300 | 0 | 0.00% (0/700) | 0.00%–0.55% | 50/50 (92.87%–100.00%) |
| DF_attack_global | First 4 boundary records | 100.00% (700/700) | 99.45%–100.00% | 15/300 | 24 | 0.00% (0/700) | 0.00%–0.55% | 50/50 (92.87%–100.00%) |
| DF_attack_local | Symbolic execution, up to 60 s each for reads and writes | 0.00% (0/700) | 0.00%–0.55% | 0/300 | 0 | 0.00% (0/700) | 0.00%–0.55% | 50/50 (92.87%–100.00%) |
| DF_attack_local | 24 boundary records | 0.00% (0/700) | 0.00%–0.55% | 0/300 | 0 | 0.00% (0/700) | 0.00%–0.55% | 50/50 (92.87%–100.00%) |
| DF_attack_local | First 4 boundary records | 100.00% (700/700) | 99.45%–100.00% | 15/300 | 28 | 0.00% (0/700) | 0.00%–0.55% | 50/50 (92.87%–100.00%) |

## How to read the counts

Seed `20261210` produced 1,000 valid inputs per program. We calibrated each set of offline measurements using 300 records in order. We then held the calibrated ranges fixed. The same 700 held-out traces were scored before and after calibration. During calibration, we counted rejections against the ranges in use when each record arrived. One rejection may require several adjustments. The JSON file reports rates and two-sided 95% Wilson intervals as fractions. The field `violation_breakdown` counts events. The field `records_by_violation_kind` counts distinct traces per cause. Several causes can overlap on one trace.

Geiger uses 14 two-bit signals per record and at most five falling transitions that produce output. All 1,000 sequences are distinct. One set of offline measurements comes from separate 60 s analyses of memory reads and writes. The other comes from the first two calibration traces. The initial sets lacked valid ranges for at least one observed memory-read instruction in 700 and 700 held-out traces, respectively. Geiger recorded 20 writes in 172 traces, 22 writes in 528 traces.

The two DF programs use the same inputs. Their effective input ends just before the first carriage return. Each program has 60 calibration prefixes and 140 held-out prefixes at each length from one to five bytes. Each prefix appears once across those two sets. The 24 separate boundary records contain 21 distinct prefixes, none shared with either set. The first four records all have the empty prefix. The 48 boundary records bring the number of complete traces to 3,048.

For each DF program we also ran symbolic execution on the measured image after board acquisition. We used the input format alone, with one to five non-CR bytes, a carriage return and zero padding to 11 bytes. The analysis used no recorded inputs or traces. Read analysis and write analysis each had a 60 s budget. Path counts apply to this input format. For each read instruction observed in the held-out traces, we compared the measured minimum and maximum with the initial symbolic bounds. For each observed write instruction we compared its set of measured destinations with the symbolic address set. The last column gives each measured write count and its frequency.

| Program | Read paths completed / unfinished | Write paths completed / unfinished | Matching read bounds | Matching write address sets | Symbolic write counts | Held-out write counts (traces) |
|---|---:|---:|---:|---:|---:|---|
| DF_attack_global | 5 / 0 | 5 / 0 | 2/2 | 2/2 | 2–6 | 2 (140), 3 (140), 4 (140), 5 (140), 6 (140) |
| DF_attack_local | 5 / 0 | 5 / 0 | 11/11 | 12/12 | 12–16 | 12 (140), 13 (140), 14 (140), 15 (140), 16 (140) |

We excluded three interrupted preliminary collections and restarted the full input sequence with halt and program-counter checks. The final collection required 19 retries for incomplete debugger observations. A retry keeps the same input and requires a matching data input log and memory-write count. Each input ID contributes one complete trace.

The eight rows reuse traces within each program. The Wilson intervals describe these samples under the stated input design. They do not bound the error rate on arbitrary firmware or traffic. Each DF program has 50 additional positive board traces, scored on the host against the same three initial and calibrated sets of offline measurements. Each set detected 50/50 before and after calibration. These traces were excluded from calibration. The six rows represent 100 positive executions. For each program, 25 case IDs also appear in the Table V board subset. These are new observations of those inputs. Geiger has no positive set. The public release contains aggregates. The per-input traces, decisions, adjustments and copies of the offline measurements remain in the private archive.
