# Appendix
> This Markdown page contains details of Formal Verification for CADA.


## Security Analysis and Verification

Under the assumptions in Section II-B, CADA's TCM and compiler toolchain conform to the criteria of a *general software-based TCM model*. This software TCM model is specified for the resource-constrained devices without hardware support (e.g., MPU, TEE, or IP encapsulation). This model realizes the TCM as a small, privileged software hypervisor residing in a reserved Flash region. In CADA, *privileged mode* refers to the execution of code in the TCM code region. The prover program updating operation *SecureUpdateRecv* cannot replace the TCM code. The MSP430F5529 provides no hardware support for privilege isolation. The TCM should meet two foundational criteria.

- *TCM Integrity*. The TCM ensures that its own code and data are isolated from untrusted provers. All sensitive operations (memory accesses, control transfers) are implemented via safe primitives that enforce fine-grained access policies and runtime atomicity.
- *Prover Integrity*. All application binaries should pass the post-instrumentation pre-load static code checking and load-time code validation. An app that fails the post-instrumentation checks is rejected at build time, and a noncompliant image is rejected during loading or before the TCM transfers control to it.

To ensure CADA's TCM integrity, we proved that the TCM conducts the modeled memory accesses and control transfers via safe primitives by verifying the security properties P1 and P2. To ensure CADA's prover integrity, since CADA checks the instrumented code and uses customized linker scripts to enforce the memory layout and the TCM conducts code validation via the internal security engine (Section IV), the integrity is enforced with property P3. Beyond TCM's conformance to the general model, CADA's technical novelty lies in its ability to enforce the multifaceted execution integrity measurement specified and proved in the model by property P4. At the implementation level, we verify the memory safety and functional correctness of TCM (P5), and demonstrate the advantage of address-key-guided evidence collection over cumulative-Hash-based evidence collection (P6).

We use the symbolic model checker nuXmv[^cavada2014] to prove P1–P4 in the Full CADA model with write address checks enabled[^cada-models] and apply Frama-C 30.0 WP+RTE[^kirchner2015] deductive verification to the deployed MSP430 C code to verify the C portion of P5. Assembly and linked images are checked separately. The two nuXmv models share the same transition rules. All 11 LTL checks in `cada_goto.smv` and nine in `cada_read.smv` pass. Three formulas occur in both files, so the 20 checks cover 17 distinct formulas.

### P1. TCM Integrity (Memory Isolation)

The measurements for remote verification and attack detection, along with the key set, are stored in TCM and inaccessible to the prover program. Specifically, due to the memory-access restrictions imposed by the compiler toolchain's instrumentation, no app can access the TCM-protected global variables *cfm* and *write_cnt*, the TCM backup data region (which contains the data input log), or the *key_set* in the TCM rodata region.

DMA write is disallowed for the app; therefore, no app can manipulate these measurements or the key set. CADA's static code validation restricts the app to the DMA read service provided by the TCM. Before each transfer, the TCM checks that the source region lies within memory accessible to the app and that the destination region lies within the app's RAM. These checks prevent the app from using DMA reads to access the measurements or the key set.

During the RA procedure, *cfm*, *write_cnt*, and the data input log can only be sent via the TCM hook functions. Measurement generation is mandated via the TCM-protected trampoline library functions; hence, only TCM can overwrite the measurements and read *key_set*. The trampoline library code and the RA-used hook functions within TCM are write-protected, preserving their integrity and preventing 𝒜 from tampering with these operations. Thus, 𝒜 cannot modify the generated measurements or produce valid evidence that conceals the compromise of 𝒫.

### P2. TCM Integrity (Control Transfer enforcement)

The TCM provides security-critical operations, thus its control transfer enforcement is of great importance. The instrumented instruction sequences, the trampoline library functions, and the hook functions, as illustrated in Section III-B, are implemented using the `DINT` instruction to turn off interrupts, ensuring runtime atomicity of these operations and avoiding interference from other components of 𝒫. As a result, even if 𝒜's malware reaches the entry point of the trampoline library function to use the security-critical operations, the privileged mode cannot induce the execution of 𝒜's own code.

In a return-oriented programming (ROP) attack, CADA's instrumentation of each `ret` and `reta` instruction in the app checks the return target before the branching action, preventing the attacker from returning to an unauthorized TCM target. The protected `reti` path restores the saved interrupt frame.

### P3. Prover Integrity

The prover program is deployable and runnable with CADA only when it is built with CADA's compiler toolchain and instrumentation script. The static code validation of CADA ensures that measurements are triggered by the control-flow events and memory read/write operations of the deployed prover. The measurements will not contain any profile information of either the TCM or any wild app, because CADA's TCM is built with the unmodified MSP430 GCC without instrumentation. Even though the wild app can be uploaded to the target MCU board via *SecureUpdate*, it fails CADA's static code validation (Section IV) and therefore cannot be launched.

Note that other software-based attestations, e.g., [^ammar2020], fail to meet this pre-execution code validation criterion, thereby allowing wild apps to execute undetected.

### P4. Measurement Features

CADA provides continuous, circumvention-resilient, and multifaceted execution-integrity measurements. To prove continuity, we use the predicate `in_prover_interval` to indicate that the device is executing 𝒫's program and require the predicate `measure_now` to hold throughout this interval, thereby ensuring that no measurement gap occurs during 𝒫's execution. To prove circumvention resilience, CADA requires the corresponding evidence to be recorded immediately for each critical event of 𝒫, preventing circumvention of the measurement process. Finally, the predicate `measure_now` requires that the measurements combine control-flow, memory-write, and memory-read evidence, rather than homogeneous evidence, thereby establishing multifaceted measurements.

### P5. Implementation-level memory safety and functional correctness

All functions in CADA's TCM use only static memory allocation, which simplifies the memory safety verification of CADA. Since CADA is developed in C, we use Frama-C to verify memory safety and functional correctness at the source code level. Specifically, for the trampoline library functions and the RA-used hook functions in the TCM, we verify and ensure the pointer safety and the bound safety of the buffer accesses. Moreover, we define correctness specifications for these functions and use Frama-C to confirm that they are correctly implemented.

We map all 11 core objects in each Full build to the checks below. The scope includes boot, instruction checking, updates, context switching, interrupt handling, evidence generation, transmission and clearing of the data input log, DMA request checks, reservation of update slots, write address checks and their tables. The two ablation builds have different object inventories.

*C contracts.* The verification unit imports the implementation sources and `RAhook.h`. Its 62 definitions match the native compiler inventory. The custom `msp430_large.yaml` description models 16-bit integers and 32-bit pointer storage. Separate compiler checks cover the ABI and 20-bit address domain. WP+RTE discharges 471 obligations for nine decoder definitions and 1,088 for the other 53 definitions. These 1,559 obligations comprise 1,512 individual report entries and 47 automatically settled termination or reachability goals. We document the separation hypotheses reported for seven functions. The separate 44-function `x86_16` reference model discharges 1,112 obligations, including its 69 write address range goals. We count neither group toward the 1,559 implementation obligations.

*Assembly and digest checks.* We match the four trampoline implementations, write address checks, interrupt path and inline assembly against explicit instruction patterns and projected transitions. Z3 finds each of 126 counterexample queries unsatisfiable and the corresponding input domains satisfiable. The checks include word alignment, byte stores, carry handling, bounds of the data input log and the distinction between ranges for individual write instructions and global ranges. KLEE compares the implementation and the reference-model SHA-256 block separately against an independent specification for symbolic input, chaining, transmission and framing. Each run completes one path with no partial paths.

*Target checks and assumptions.* We build all four Full configurations with MSP430 GCC. We check object inclusion, protected storage, ABI constants, 31 distinct entry addresses and 63 non-reset vectors. Each image passes 72 instruction-simulator checkpoints covering transfers, repeated evidence readout, context restoration, task return, updates and exhaustion of the update counter. The argument assumes the documented memory separation, valid stacks, reserved registers, interrupt discipline, immutable sorted tables and correct peripheral behavior. Flash operations must eventually complete. UART waits depend on the environment. The simulator reports an unimplemented read at `0x0144`. Its checkpoints do not establish physical flash timing, power-loss recovery or equivalence of every machine instruction to C. The scope of P5 is the set of specified contracts and transitions across the whole TCM under these assumptions.

### P6. Collision Resistance of Elastic Evidence Collection

CADA's cumulative-Hash-based evidence collection uses the SHA256 hash algorithm to achieve cryptographic collision resistance of code addresses. In contrast, address-key-guided evidence collection provides system-level collision-free behavior with higher efficiency.

According to P1, 𝒜 cannot tamper with the TCM-protected address-key set *key_set* and thus cannot construct the correct control-flow measurement for a compromised control-flow event. For a control-flow event with *iTarget* and a valid evidence pair (*cfm*, *write_cnt*), forging the pair requires 𝒜 to satisfy two independent constraints.

First, as *cfm* ← *key* ⊕ *iTarget* ⊕ *prev_cfm*, and the 32-bit key in *key_set* is unknown to 𝒜, the probability of guessing a matching *cfm* is *P*<sub>*cfm*</sub> = 2⁻³².

Second, *write_cnt* records the cumulative number of memory writes along a specific dynamic path.
Because different inputs may yield different paths and cause distinct counts for the same indirect branching target, *iTarget* is only weakly correlated with *write_cnt*. As a result, 𝒜 must also predict the exact runtime state.

Assuming that the variation of *write_cnt* provides *n*-bits of entropy, the joint probability of a successful collision is *P*<sub>*total*</sub> = 2⁻⁽³²⁺ⁿ⁾. For 𝒜 without knowledge of 𝒫's code, *n* = 16 and *P*<sub>*total*</sub> = 2⁻⁴⁸ ≈ 3.55 × 10⁻¹⁵. For 𝒜 with knowledge of 𝒫's code but without knowledge of the key set, *P*<sub>*total*</sub> = 2⁻³² ≈ 2.33 × 10⁻¹⁰.

### Side-Channel Considerations in Semi-Physical Scenarios

Although high-resolution physical DPA/EMA probing falls outside the remote-attacker model of purely software-based RA, lightweight hardening against timing and coarse power side channels could be considered in semi-physical access scenarios.

**Implemented behavior.** The prototype selects one of two pre-provisioned key sets. Before waiting for a *prover-start* challenge, the TCM computes `random_index = (TA0R ^ UCSCTL0 ^ TCM_TLV) & 1u`. The three values are the timer count, a clock control register value and the device information word at `0x1A0A`. The `R` command uses the low bit of the XOR result to select set 0 or 1. The `T` and `U` commands select sets 0 and 1 directly. The experiments use fixed sets. The selection rule has no measured entropy bound. Lookup time in `check_write_addr_range` can depend on the matched entry. The cumulative SHA-256 chain starts with a zero digest.

**Optional measures.** These include (1) inserting session-seeded short random NOP jitter around `KeyGen` lookups and XOR accumulation, (2) aligning branch execution cycles in `KeyGen` and `check_write_addr_range` (constant-time per-site slice scanning) to reduce timing leakage of key indices or hit offsets, and (3) rotating pre-shared key pools or enabling challenge-chained *HashCFevnt*. Key rotation could limit trace collection per key. A challenge-chained hash would also require a corresponding verifier change. We did not implement these measures in the reported experiments or evaluate their cost or leakage reduction.

[^cavada2014]: R. Cavada, A. Cimatti, M. Dorigatti, A. Griggio, A. Mariotti, A. Micheli, S. Mover, M. Roveri, and S. Tonetta, “The nuXmv symbolic model checker,” in *CAV ’14*, Springer, 2014, pp. 334–342.

[^cada-models]: The nuXmv models are [`cada_goto.smv`](./cada_goto.smv) and [`cada_read.smv`](./cada_read.smv).

[^kirchner2015]: F. Kirchner, N. Kosmatov, V. Prevosto, J. Signoles, and B. Yakobowski, “Frama-C: A software analysis perspective,” *Formal Aspects of Computing*, vol. 27, no. 3, pp. 573–609, 2015.

[^ammar2020]: M. Ammar and B. Crispo, “Verify&Revive: Secure Detection and Recovery of Compromised Low-end Embedded Devices,” in *ACSAC ’20*, ACM, 2020, pp. 717–732.

## Pre requisites

Use nuXmv 2.1.0 to reproduce the protocol checks. The implementation checks for P5 have separate requirements under [Reproduction](#reproduction).

## nuXmv for verify CADA

Run the supplied [command file](cmd.txt) from this directory with each model.

```sh
nuXmv -source cmd.txt cada_goto.smv
nuXmv -source cmd.txt cada_read.smv
```

Compare the output with the [control-transfer log](nuxmv_cada_goto.log) and [memory-access log](nuxmv_cada_read.log). Each run must produce an initial state in `boot`. A run with no initial state cannot support any of the claims below. The logs contain 11 and nine successful LTL checks, respectively. Each also contains a separate `AG EX TRUE` check for deadlocks and 33 `EF` checks for reachable events. Both files use the same transition rules, so the repeated reachability checks do not constitute independent experiments.

For a negative control, start a fresh interactive session with `nuXmv -int cada_goto.smv` or `nuXmv -int cada_read.smv`. Run `go_msat` and then `check_ltlspec_ic3 -i -p "G FALSE"`. Expect a counterexample. The negative control is separate from the 20 reported LTL checks.

## Formal Verification for Security Properties

The two files model the Full protocol with write address checks enabled. They share the same transition rules and group different temporal checks. We use `G` for every step on a path and `X` for its next step. A step represents a protocol action, which may span multiple MCU instructions. The initial state, the totality check and the reachability queries in `cmd.txt` guard against vacuous results.

**Verified Security Properties and LTL Formulas**

F1–F14 retain their original identifiers and goals. The source column gives the line in `cada_goto.smv` or `cada_read.smv`. F15 and F16 check write address ranges. F17 checks interrupt masking and the order of the two hook stages. F4, F15 and F16 appear in both files. Each shared formula contributes two results and one distinct formula.

| Property | Formula ID | Goal | Source | LTL formula |
|---|---|---|---|---|
| P1 | F1 | Prover isolation from TCM data | `read:141` | `G((exec_state = rd_gate & in_tcm_data) -> (!APr & X (exec_state = terminated & !mem_read_measured)))` |
| P1 | F2 | Prover cannot use DMA write | `read:142` | `G((prover_executing & request = direct_dma -> X (exec_state = terminated & !DMA_APw)) & (X DMA_APw <-> (exec_state = dma_gate & dma_source in {app_ram, app_code, app_ro} & dma_destination_ram & dma_buffers_valid & !dma_busy)))` |
| P1 | F3 | Prover cannot write the evidence and key set | `read:143` | `G((exec_state = wr_gate & in_tcm_data) -> (!APw & X (exec_state = terminated & !mem_write_measured)))` |
| P1 | F4 | Prover can only send evidence through the TCM hook function | `goto:145`, `read:144` | `G(evidence_sent -> sent_through_hook)` |
| P1 | F5 | Write protection from the prover on trampoline code and hook function | `read:145` | `G((exec_state = wr_gate & in_tcm_code) -> !APw)` |
| P2 | F6 | Trampoline-code runtime atomicity | `goto:141` | `G(in_trampoline -> (interrupts_masked & X (exec_state = restore \| exec_state = terminated)))` |
| P2 | F7 | Trampoline cannot be interrupted | `goto:142` | `G((trampoline_call -> X (in_trampoline & interrupts_masked)) & ((prover_executing & request = direct_entry \| exec_state = cf_gate & !APx) -> X (exec_state = terminated & !ctrl_flow_measured)))` |
| P3 | F8 | Prover can generate evidence only if instrumented correctly | `goto:143` | `G(trampoline_call -> prover_instrumented)` |
| P3 | F9 | Ensures prover instrumentation | `goto:144` | `G(prover_executing -> prover_instrumented)` |
| P4 | F10 | Continuous measurements | `goto:146` | `G(in_prover_interval -> measure_now)` |
| P4 | F11 | Circumvention-resilient measurements | `goto:147` | `G(ctrl_event -> X ctrl_flow_measured)` |
| P4 | F12 | Circumvention-resilient measurements | `read:146` | `G(prover_data_write -> X mem_write_measured)` |
| P4 | F13 | Circumvention-resilient measurements | `read:147` | `G(prover_data_read -> X mem_read_measured)` |
| P4 | F14 | Multi-faceted execution-integrity measurements | `goto:148` | `G((X ctrl_flow_measured -> ctrl_event) & (X mem_write_measured -> prover_data_write) & (X mem_read_measured -> prover_data_read) & (ctrl_event -> X (event_count = mem_write_count)))` |
| P4 | F15 | Stop a rejected store and signal the violation | `goto:149`, `read:148` | `G(prover_illegal_write -> X (exec_state = terminated & write_range_violation))` |
| P4 | F16 | An accepted store uses the applicable range | `goto:150`, `read:149` | `G(prover_data_write -> in_sym_write_range)` |
| P1, P2 | F17 | Mask both hook stages and complete the ordered response | `goto:151` | `G((in_hook_function -> interrupts_masked) & (send_request -> X (exec_state = first_hook & X (exec_state = log_hook & X evidence_sent))))` |

**Interpretation and scope**

- **P1.** A 20-bit operand address `i` is separate from the execution state. The access policy uses half-open ranges, including protected RAM starting at `0x2400`, application RAM starting at `0x2c00` and application code starting at `0x4400`. The model checks the response to requests for protected data, writes to TCM code, direct DMA programming and a complete evidence response. A direct DMA request stops execution. A TCM-mediated copy requires an application source, application RAM destination, valid buffers and an idle channel. The buffer predicate abstracts length, separation and return-frame checks. P5 covers these implementation details.
- **P2.** The model serializes calls, services and returns. A request can arrive during a masked service. The service must complete or stop before any other application action. F6 and F7 cover this interval and rejection of invalid transfers. They permit a normal return or a later stop. The linked library classification and branch markers are abstract inputs. F17 applies to the two logical stages of a complete Full response.
- **P3.** Validation samples instrumentation and layout status before launch. Both successful admission and rejection are reachable. F8 and F9 use the stored instrumentation status. They rely on the correctness of the checks that provide it. They cannot establish that every possible binary was compiled by a particular compiler.
- **P4.** `measure_now` denotes an active measurement session. The transition rules set it on launch and clear it on completion or stop. F10 tests it independently of the active-state predicate. F11–F13 concern accepted events. F14 checks the converse correspondence and the count saved at a transfer. A read that fills the log produces its last record and stops execution. The model abstracts the log’s capacity through a last-word input. It does not represent the complete log or compute the XOR or SHA-256 digest.
- **Write addresses (F15 and F16).** A successful CPU write must pass basic bounds and alignment checks and match the intervals for its instruction when present. Only an instruction without a site entry can use the global ranges. The three input flags for table membership describe the result of the offline table lookup. This check concerns how the result is used. Range generation and coverage of program inputs require separate evidence.

The 33 reachability queries cover admission and rejection, a new launch after normal return, both permitted and prohibited operations, interrupt masking, both hook stages, repeated requests, a nonzero write count at a transfer and log exhaustion. An `EF` result establishes the existence of a modeled path. It gives no frequency estimate for a physical board.

## Complete File Inventory

P5 covers implementation-level memory safety and functional correctness of the **entire `full_CADA` TCM**. Each result is conditional on its specification and environment. The 44-function C model, deployed-source obligations, assembly checks and simulator checkpoints use different units and have separate totals.

The matching linker script places aligned library instructions and constants in the protected range. Compiler metadata stays out of the instruction stream. The four Full CADA builds each link 11 objects, including one trampoline implementation. The supplied image has four global ranges and no rows for individual write instructions. Generated application tables require separate validation. The update fixture carries 456 payload bytes. The simulator uses the current layout and the checksums bind the reported runs. The two ablations share implementation and placement changes but have their own 10-object inventories. Their results are outside this Full manifest.

| Files | Evidence | Scope |
|---|---|---|
| `cada_read.smv`, `cada_goto.smv`, `cmd.txt` | nuXmv models and commands | P1–P4 |
| `nuxmv_cada_read.log`, `nuxmv_cada_goto.log` | 9/9 and 11/11 LTL checks | 17 distinct formulas across 20 checks, separate from P5 |
| `check_CADA_api.c`, `framac_cmd.txt` | Original 44-function C model and three WP commands | Frama-C 30.0, `x86_16` |
| `framac_full_tcm_combined.log` | 1,112/1,112 with Alt-Ergo and CVC4 | 26 Terminating, 26 Unreachable, 759 Qed, 290 Alt-Ergo and 11 CVC4 |
| `framac_full_tcm_cvc4.log` | 1,106/1,112 with CVC4 alone | Three Unknown and three Timeout in the write address range subset |
| `framac_write_addr_range.log` | 69/69 for `check_write_addr_range_model` and `write_mov_checked_fun` | Subset of the 1,112 goals |
| [p5/wp_decoder.log](p5/wp_decoder.log) | 471/471 for 9 functions | Decoding and instrumentation prefixes |
| [p5/wp_core.log](p5/wp_core.log) | 1,088/1,088 for 53 other functions | Boot, image verification, CFI, measurements, UART, log reclamation, DMA, update reservation, context adapters and application hooks |
| [p5/wp_goals.csv](p5/wp_goals.csv) | 1,512 exported goal records with file, line, function and verdict | WP gave a line for 1,452 records. The 60 records with `line=0` and `location=function_file` use the unique source file of the same function, with no invented source line (38 exits, 22 terminates). The WP summaries also count 47 automatic Terminating/Unreachable items. The two disjoint groups total **1,559/1,559**. |
| [p5/wp_assumptions.csv](p5/wp_assumptions.csv) | 32 model functions and 7 implementation functions with WP memory-model notices | One row per scope and function, with log references. Repeated notices are consolidated. |
| [p5/assembly.log](p5/assembly.log) | 126 unsatisfiable counterexample queries with satisfiable preconditions, plus structural checks | Handwritten MSP430 assembly, 17 typed C reference functions, four variants, interrupt dispatch and inline bindings |
| [p5/sha.log](p5/sha.log) | Two KLEE runs, each with one completed symbolic path and zero partial paths | Deployed SHA-256 source and the original model block, compared separately with an independent computation |
| [p5/target.log](p5/target.log) | Four GCC builds, layout checks and 72 instruction-simulator checkpoints per build | Default sample, actual update package and an additional multi-chunk fixture |
| [p5/source.sha256](p5/source.sha256) | 49 input file hashes relative to `full_CADA/` | Source snapshot, verification code, application, linker and build inputs |
| [p5/results.sha256](p5/results.sha256) | Hashes relative to `p5/` | Integrity check of the published evidence and source manifest |

### Implementation goal accounting

| Source | C definitions | Exported goals | Of which `ensures` | Of which `assert_rte` | Without a WP line |
|---|---:|---:|---:|---:|---:|
| `core.c` | 26 | 847 | 84 | 49 | 32 |
| `secureContextSwitch.c` | 2 | 6 | 4 | 0 | 0 |
| `KeyGen.c` | 1 | 9 | 6 | 2 | 0 |
| `XorCompute.c` | 9 | 107 | 36 | 20 | 3 |
| `secureUpdate.c` | 11 | 257 | 26 | 15 | 14 |
| `secureValue.c` | 1 | 34 | 5 | 0 | 1 |
| `sha256_msp430.c` | 10 | 241 | 29 | 66 | 9 |
| `RAhook.h` | 2 | 11 | 4 | 0 | 1 |
| **Total** | 62 | 1,512 | 194 | 152 | 60 |

The last three columns are subsets of the exported goals. Every definition has a postcondition goal. The 152 RTE assertions cover 65 memory accesses, 53 index bounds, 33 signed overflows and one shift. A zero indicates no separately emitted goal with this prefix. The data-only object has no C function. The 47 automatic items appear only in the 1,559-goal total.

### Component coverage

The build selects one of `virt_fun.s`, `virt_fun_hash.s`, `virt_fun_withoutMeasurement.s` and `virt_fun_hash_withoutMeasurement.s`. Each build links the following 11 objects. `RAhook.h` is also checked because it provides application-side helpers and the update and DMA transfers.

| Linked object | Checked behavior and evidence |
|---|---|
| `core.o` | WP checks the cold/restart entry contracts, two passes, instruction fetch and bounded progress, three accepted write-prefix shapes, call prefixes, ordered CFI boundary collection, buffered flush and binary search. WP also checks source and destination windows, frame exclusion, DMA0 register cleanup on completion and restoration of the trigger selector. A successful launch requires both passes and a valid entry. The decoder properties specify these checks, without a theorem covering every possible MSP430 instruction encoding. |
| `virt_fun*.o` | Each variant has seven control transfers, fourteen word stores, five byte stores, one entry for logging memory-read values, two TCM hook functions for sending evidence, one update transfer and one DMA transfer. The script checks the instruction forms and compares their projected effects against C and bit-vector specifications. |
| `write_range_check.o` | Symbolic branch conditions for target and alignment checks, NOP landing pair, table selection, per-row search, priority of ranges for individual write instructions over global ranges, restoration on acceptance and terminal transfer on rejection. Loop steps use a nonzero remaining count and a table bound. |
| `write_addr_table.o` | Initializers are included in the C input. Linked table addresses, alignment, entry sizes, counts, ordering, interval bounds and default contents are checked. The supplied table enables the write address range check (WR-on). It has four global ranges and no rows for individual write instructions. An application-specific table must be checked again after generation. |
| `KeyGen.o` | WP proves index wrap, bounds and selection for either pool, with arbitrary read-only pool contents. The ELF checks both protected 4,096-byte allocations. |
| `XorCompute.o` | WP checks preservation of the control-flow measurement and its associated memory-write count, byte ordering and output lengths. The simulator compares all six measured control transfers against the linked sequence of address keys and a cumulative 32-bit reference. |
| `sha256_msp430.o` | WP checks memory accesses, feed-forward, padding, state reset, message construction, counter preservation and output lengths. KLEE checks digest values. Simulator results for six successive control events use Python `hashlib` as an independent oracle. |
| `secureValue.o` | WP checks cursor bounds, traversal, six transmitted bytes per log byte, segment selection and cursor restoration. The simulator checks two successive readouts and a subsequent empty read. Physical erase and UART progress require the device assumptions below. |
| `secureUpdate.o` | WP checks byte reception, 512-byte chunks, the 32 KiB staging bound, 16 persistent slot positions, field decoding, destination spans, zero fill, copy postconditions and verification before dispatch. The simulator covers the sample, a multi-chunk fixture, restart and slot exhaustion. |
| `protected_isr.o` | All 63 hardware-vector entries and their linked addresses are checked. Slot 47 dispatches to the secure UART ISR, which serves as the prover's verification agent. The other 62 load a vector and use the common frame handler. |
| `secureContextSwitch.o` | WP checks the abstract destination and packed PC/SR postconditions. Assembly checks cover range and alignment checks, the two saved frame words and return with `RETI`. This interface preserves the interrupt frame. It does not copy the whole application RAM. |

The two TCM hook functions for attestation are `sendXor → XorResult` and `sendValue → secureValue`. The first sends the latest control-flow measurement and the memory-write count recorded at that event. The second sends the data input log. For cumulative Hash, the verification agent calls `sha256_send_with_write_count` directly to send the digest and memory-write count. The *SecureUpdateRecv* operation follows the path `sendUpdate → secureUpdate → receiveUpdate`. The *evidence-send* challenges `X` and `H` request a combined response over UART. Lowercase `x`, `h`, `v` and `r` retain the individual services. `RAhook.h` provides `initUART` and `cada_exit`, which are included in the 62 C definitions. The update and DMA macros are checked separately as transfers to `0xfeda` and `0xff52`.

### Proof interpretation

- The original `check_CADA_api.c` has SHA-256 `36c2f6aef96c338bfad08a9392d123e272f78909c3e2e836ea783df5e47ad44f`. Its 44 definitions comprise 23 control-flow/read/word-write models, two range functions, `KeyGen`, nine XOR/conversion/UART functions and nine SHA functions. Of these, 38 have `ensures`. The six definitions `load_be32`, `shaHelper`, `SHA_2`, `sha256_update_chain`, `sha256_compute` and `sha256_compute_no_send` have `assigns` without an output `ensures`. Four also have `requires`. This baseline remains available exactly as measured.
- The implementation harness `frama_c_check/p5/p5.c` includes the actual C sources and `RAhook.h`. The driver obtains a function inventory from the preprocessed translation unit using Clang's AST, matches it to the RTE selections and checks every WP report verdict. Clang enumerates definitions. Separately, `frama_c_check/p5/target.py` extracts function names from the original MSP430 GCC trees without the WP adapter. That separate compilation enables `-Wall -Wextra -Werror -Wshadow -Wformat=2`. Its 60 firmware definitions and two header functions match the WP selection. See the per-file `NATIVE` rows in [p5/target.log](p5/target.log). This name comparison does not establish equivalence of function bodies. WP uses the source tree’s `frama_c_check/p5/msp430_large.yaml` machine description, 16-bit `int`, 32-bit `long` and pointer storage, 64-bit `long long`, unsigned `char`, two-byte alignment for wider scalars and little-endian layout. The GCC large model uses a 20-bit address domain. The WP description approximates pointer-sized arithmetic with 32-bit types. The target checks `__UINTPTR_MAX__ == 0xfffff` and casts via `__UINTPTR_TYPE__` at hardware interfaces. Explicit bounds and linked intervals carry the address constraints.
- The 126 Z3 queries comprise two checks of reference predicates, ten guard or loop-step checks, 28 queries per variant including DMA frame and task-completion checks and two interrupt checks. `assembly.py` reads the assembly source. `reference.py` interprets the supported unsigned integer subset of the typed Clang AST for `transitions.c`. Five tail transfers per variant are checked structurally, with the corresponding destination checked separately. Helper effects use contracts. The verification relates specified data, flags, destinations, frames and counter effects. Compiler correctness, the instruction semantics used by the checker and unspecified scratch state remain outside this relation.
- The executable reference accounts for input carry on `ADDC`/`SUBC`, valid packed BCD on `DADD`, byte-width updates and the lower address bound of the data input log. The original model simplifies these operations and resets the read pointer at its lower bound. The deployment performs the final in-range store and takes the stop branch on exhaustion. Similarly, rejected stores leave the target and count unchanged while taking the stop branch with interrupts disabled. Applying the legacy returning-path SR guarantee at this stop would be incorrect.
- KLEE operates on host LLVM bitcode with fixed-width SHA operands. The reference uses a separate 64-word schedule, constants derived from prime roots, symbolic compression input and chaining state, and a symbolic 32-byte prior digest followed by a little-endian 64-bit event. Tests cover both output modes and symbolic hexadecimal payloads of lengths 1, 2, 4, 8, 16 and 32. The deployed output check includes a symbolic 16-bit event count. KLEE supplements WP for output values. It is not part of the board firmware.

### Assumptions and deployment boundary

1. The verification adapter is `frama_c_check/p5/msp430.h` in the `CADA_code/full_CADA` source tree. Its checksum is listed in [p5/source.sha256](p5/source.sha256). It removes target attributes and volatile qualifiers for sequential WP, models registers as snapshots, replaces physical memory operations with checked windows and represents UART reception by byte steps. The proof assumes stable inputs for each atomic step, the specified interrupt discipline and correct register, flash and UART behavior. The DMA adapter checks admission and register state. Actual byte transfer, completion flags and exclusivity of the channel rely on the peripheral contract. The flash adapter assumes that each operation has a finite BUSY interval of 0 through 2³²−1 poll steps. WP checks the decreasing count and status at exit. The target polls the hardware without imposing a timeout. UART waits, reset and transfers out of C have conditional return contracts. No bound on external response time or proof of power-loss recovery follows.
2. The CFI list occupies `0x1c400–0x243ff` during initial checking or `0x14400–0x1c3ff` while an update occupies the staging bank. Their logical arrays are disjoint during each use. The CFI list is consumed before RO data replaces it. The data input log reuses part of the staging bank after launch. After UART transmission finishes, the TCM clears the log by erasing the affected segments and resetting the cursors. The erase adapter records a command to a permitted address. It assumes correct erase, completion, locking and exclusive bank ownership. The device's controller distinguishes bank and segment operations as described in TI's flash controller guide, SLAU392F (`slau392f.pdf`).
3. The *SecureUpdateRecv* operation accepts the existing two-byte big-endian length and nine-byte section records. The update linker places its entry at `0x4400`. The TCM records the exclusive end at `0x1047e–0x1047f`, after the 63 two-byte vector slots. A blank marker selects the original linked `main` and `__etext`. The UART slot stays reserved. The update counter uses 16 slots in `0x10200–0x103ff`. *SecureUpdateRecv* consumes one slot after complete receipt and before deployment. A later rejection still consumes the slot. The transport acknowledges the length and chunks with `T` when accepted. Exhaustion returns `0x15`. Trusted maintenance personnel reprovision the key sets and reset the update counter together.
4. The target checker verifies the linked memory layout, including register addresses, scratch buffers, read-only data, address-key sets and vectors. Stack estimates are 224 bytes for boot/update/DMA, 92 for the UART interrupt and 370 for the control-flow helper, against 770 available bytes on the protected stack in these builds. The calculation uses compiler frame metadata, possible direct and register call targets, 32 bytes per library helper and no nested interrupt. Application-side calls require a valid disjoint stack with room for saved registers and return slots. A valid ABI, reserved registers, sorted immutable rows for individual write instructions and noninterfering interrupt handlers are required.
5. The GDB instruction simulator uses `--memory-region 0xff00,0x80` to load the complete trampoline region. It reports reads of `0x0144` as unimplemented HW MULT. The simulated UART byte delivery, flash contents and interrupt frames allow control-flow tests. Device erase timing, UART timing and physical side effects require hardware. The DFA hardware comparison is a separate data collection. The P5 scripts neither reproduce that experiment nor bind it to a new firmware build.

### Reproduction

Use the matching `CADA_code/full_CADA` source tree. `P5_DATA` denotes this dataset's `p5` directory. `WORK` is a fresh scratch directory outside both public trees. `GCC_ORIGINAL` and `GCC_INSTRUMENTED` name the two MSP430 GCC installation roots.

```bash
sha256sum -c "$P5_DATA/source.sha256"
(cd "$P5_DATA" && sha256sum -c results.sha256)
python3 -B frama_c_check/p5/prove.py --work "$WORK" --output "$WORK/wp"
python3 -B frama_c_check/p5/assembly.py
python3 -B frama_c_check/p5/sha.py --work "$WORK"
python3 -B frama_c_check/p5/target.py --gcc-original "$GCC_ORIGINAL" --gcc-instrumented "$GCC_INSTRUMENTED" --work "$WORK" --simulate
```

The recorded environment used Python 3, Frama-C 30.0 Zinc with Why3 1.7.2, Alt-Ergo 2.6.0, CVC4 1.8, Z3 4.13.1, `z3-solver` 4.13.0, Clang/LLVM 13, KLEE 3.2-pre with Z3, GNU Make and MSP430 GCC 9.2.0.50. GDB needs simulator support and its runtime libraries. Omit `--simulate` for the build and layout checks alone. The WP run uses two workers with a 15-second per-prover timeout. The decoder group also disables four formula simplifications (`-wp-no-let -wp-no-core -wp-no-pruning -wp-no-ground`). All functions and RTE obligations remain selected. The original C model uses the [three commands](framac_cmd.txt) from this dataset directory or `frama_c_check/cmd.txt` from the code tree.

For P1–P4, use the [nuXmv commands and expected results](#nuxmv-for-verify-cada) above.
