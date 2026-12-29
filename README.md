# Verilog sequential circuits

[![Verilog RTL](assets/verilog.svg)](rtl/design.v) [![RTL and gate-level regression](https://github.com/CircuitSage25/Verilog-Sequential-Circuits/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/CircuitSage25/Verilog-Sequential-Circuits/actions/workflows/verify.yml)

A latch, flip-flops, an enabled register, a reversible counter and a shift register share one set of input data.

[**Verilog RTL**](rtl/design.v) · [SystemVerilog testbench](tb/bench.sv) · [Required](#simulation-results-required) · [Observed](#simulation-results-observed) · [Run logs](results/summary.txt)

## 274 clock cycles checked

A change between rising edges updates the open latch while the flip-flops hold their values. The bench checks both behaviors.

## Simulation Results (Required)

The annotated reference below pairs the test requirements with the original simulation output.

A downward count from zero must wrap to `0xF`. A parallel load must take priority over the serial shift.

![Annotated reference for Storage and counter rollover](results/simulation.png)

## Simulation Results (Observed)

Native GTKWave 3.3.121 capture from the Icarus Verilog simulation. Marker times are in nanoseconds and bus values are hexadecimal.

**176 ns** · After the 175 ns edge, `count=F` and `shift=81` with `load=1`.

![GTKWave capture of Storage and counter rollover](results/gtkwave.png)

<details>
<summary>Reopen this waveform in GTKWave</summary>

After installing the project dependencies and GTKWave, run `make verify` from the repository root. Open the generated trace with the saved signal layout and marker.

```sh
gtkwave -6 -r results/gtkwave.rc build/trace.vcd results/gtkwave.gtkw
```

</details>

## Architecture and operating rules

```mermaid
flowchart LR
  D[Eight-bit data] --> L[Transparent latch]
  G[Gate] --> L
  D --> B[D flip-flop and enabled register]
  D --> S[Bidirectional shift register]
  C[Clock and controls] --> B
  C --> T[T flip-flop and counter]
  C --> S
```

In `storage`, the latch follows `data[0]` while `gate` is high and retains the last value otherwise. This intentional latch has no reset. It must first be opened with known data. The clocked bank uses rising edges and synchronous active-high reset.

| Output | Update when reset is low |
|---|---|
| dff | Capture data bit 0 every edge |
| tff | Toggle when enabled |
| held | Capture all eight bits when enabled |
| count | Increment if up, otherwise decrement, modulo 16 when enabled |
| shift | Load data if load is set. Otherwise shift only when enabled. Up inserts serial at bit 0, down at bit 7. |

Nonblocking assignments preserve simultaneous state updates. The shift register gives reset priority over load, then enable, then hold.

## How the testbench works

A reference state is sampled before and after each rising edge. The bench inverts the data during the high phase to check latch transparency and clocked stability. Directed wrap sequences precede four sweeps of all 64 control patterns.

```text
PASS 274 cycles | 64 controls | up wraps 4 | down wraps 4
```

| Check | Recorded output |
|---|---|
| RTL simulation | [Icarus 12.0](results/rtl.log) · [Verilator 5.032](results/verilator.log) |
| Generic synthesis | [Yosys 0.52 cell counts](results/synthesis.txt) |
| Netlist simulation | [Icarus replay](results/netlist.log) |

**Fault injection** · The bench detected an inverted latch enable, a disabled right shift and a counter that stopped decrementing. The [fault log](results/faults.txt) shows the expected failures from these temporary copies. The unmodified design passed all three simulation runs.

## Run the tests

From the repository root on Linux, use `make sim` for an Icarus trace or `make verify` for the full regression, including fault injection. Open `build/trace.vcd` or `build/netlist.vcd` in GTKWave.

<details>
<summary><strong>Install dependencies and reproduce the annotated reference</strong></summary>

Use Python 3.10+, GNU Make, a C++ compiler and Verilator 5 with timing support. On Ubuntu 24.04 or Debian 13, from the repository root, run

```sh
sudo apt-get update
sudo apt-get install -y make g++ python3 iverilog verilator yosys gtkwave
make sim                  # Icarus and VCD
make verify               # both simulators, synthesis, netlist, faults and docs
gtkwave -6 -r results/gtkwave.rc build/trace.vcd results/gtkwave.gtkw
```

For a fresh annotated reference, install Playwright in a Python virtual environment, run `python -m playwright install chromium` and use `make capture`. The script uses system Chromium if available. It leaves the GTKWave capture unchanged.

[RTL](rtl/design.v) contains the hardware. [Testbench](tb/bench.sv) holds the reference checks. [Scripts](scripts/) automate builds, documentation checks and trace rendering. Local outputs including `netlist.vcd` stay under ignored `build/`.

GitHub language statistics cover the Verilog implementation. The SystemVerilog testbench and Python automation are included in the repository and excluded from the language breakdown.

</details>

## Limits and next experiment

One ideal clock. No setup, hold or metastability modeling. The latch is intentional for this comparison. The tests use simulation only.

Parameterize the storage width and add formal hold properties. Generic cell counts can include scope metadata and do not establish physical area, power or timing.

## RTL and netlist comparison

`make verify` [compares the traces](scripts/compare.py) of all 6 monitored outputs from the first reset edge at 5 ns. It checks settled values and transition times, including X and Z bits, and reports the first difference. See `build/comparison.txt` for the interval checked. This covers the simulated inputs with zero gate delays.

## Interview questions

How does a closed latch differ from a disabled register? What should happen when load and enable coincide?

## References and license

[Icarus documentation](https://steveicarus.github.io/iverilog/) · [Verilator guide](https://verilator.org/guide/latest/) · [Yosys documentation](https://yosyshq.readthedocs.io/projects/yosys/en/latest/) · [MIT](LICENSE)

[Portfolio](https://github.com/CircuitSage25/ECE-Engineering-Portfolio) · [Digital logic results](https://github.com/CircuitSage25/ECE-Engineering-Portfolio/blob/main/DIGITAL_LOGIC_RESULTS.md) · [Verilog-Arithmetic-Circuits](https://github.com/CircuitSage25/Verilog-Arithmetic-Circuits)
