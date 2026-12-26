# Sequential circuits

**CircuitSage25 · Day 1 · Project 03/50** · [ECE-Engineering-Portfolio](https://github.com/CircuitSage25/ECE-Engineering-Portfolio)

Show how the same data behaves in a transparent latch, flip-flops, an enabled register, a reversible counter and a shift register.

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

## Verification and measured results

A reference state is sampled before and after each rising edge. The bench inverts the data during the high phase to check latch transparency and clocked stability. Directed wrap sequences precede four sweeps of all 64 control patterns.

```text
PASS 274 cycles | 64 controls | up wraps 4 | down wraps 4
```

At 165 ns the counter wraps from F to 0. At 175 ns it decrements back to F while the shift register loads 81 hex. The run counted four wraps in each direction.

![Simulation waveform and Icarus run log](results/simulation.png)

The screenshot captures a selected interval from the Icarus VCD and the full-run console summary. The horizontal scale is simulation time. Bus values are hexadecimal. X denotes an unknown value before initialization.

| Check | Evidence |
|---|---|
| Icarus Verilog 12.0, self-checking RTL | [Run log](results/rtl.log) |
| Verilator 5.032, lint and independent RTL execution | [Run log](results/verilator.log) |
| Yosys 0.52, generic synthesis and structural checks | [Cell breakdown](results/synthesis.txt) |
| Icarus replay of the synthesized netlist | [Run log](results/netlist.log) |

As a negative control, [three deliberately faulty variants](results/faults.txt) each compiled and then triggered a testbench failure. Run `python3 scripts/faults.py` to repeat this check in temporary directories. The failures in that log are expected.

Each clean execution runs the same assertions and must produce the same summary. The [versioned summary](results/summary.txt) records all three runs. Generic cell statistics can include scope metadata. They do not measure device utilization, area, power or timing.

## Reproduce on Linux

Use Python 3.10+, GNU Make, a C++ compiler and Verilator 5 with timing support. On Ubuntu 24.04 or Debian 13, from the repository root, run

```sh
sudo apt-get update
sudo apt-get install -y make g++ python3 iverilog verilator yosys gtkwave
make sim                  # Icarus and VCD
make verify               # both simulators, synthesis, gate replay and docs
gtkwave build/trace.vcd   # optional graphical inspection
```

For a fresh screenshot, install Playwright in a Python virtual environment, run `python -m playwright install chromium` and use `make capture`. The script uses system Chromium if available. It refreshes the files under `results/`.

[RTL](rtl/design.v) contains the hardware. [Testbench](tb/bench.sv) holds the reference checks. [Scripts](scripts/) automate builds, documentation checks and trace rendering. Local outputs including `netlist.vcd` stay under ignored `build/`.

## Limits and next experiment

One ideal clock. No setup, hold or metastability modeling. The latch is intentional for this comparison. No board test was performed.

Parameterize the storage width and add formal hold properties.

## Interview questions

How does a closed latch differ from a disabled register? What should happen when load and enable coincide?

## References and license

[Icarus documentation](https://steveicarus.github.io/iverilog/) · [Verilator guide](https://verilator.org/guide/latest/) · [Yosys documentation](https://yosyshq.readthedocs.io/projects/yosys/en/latest/) · [MIT](LICENSE)

Related project · [Verilog-Arithmetic-Circuits](https://github.com/CircuitSage25/Verilog-Arithmetic-Circuits)
