"""Rebuild the design and compare independent simulation runs."""
from pathlib import Path
import subprocess
import sys
import shutil

TOP = "storage"
build = Path("build")
build.mkdir(exist_ok=True)
sources = sorted(Path("rtl").rglob("*.v"))
bench = Path("tb/bench.sv")


def run(*args, log=None):
    result = subprocess.run(args, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            timeout=120 if args[0] in ("vvp", build / "obj/Vbench") else None)
    if log:
        (build / log).write_text(result.stdout)
    if result.returncode:
        sys.exit(result.stdout)
    return result.stdout


def simulate(files, label):
    run("iverilog", "-g2012", "-Wall", "-DLOCAL_TEST", "-s", "bench",
        "-o", build / label, *files, bench, log=label + "-compile.log")
    return run("vvp", "-N", build / label, log=label + ".log")


def passing(text):
    lines = [line for line in text.splitlines() if line.startswith("PASS ")]
    if len(lines) != 1:
        sys.exit(text)
    return lines[0]


tools = ["iverilog", "vvp"]
if "--sim" not in sys.argv:
    tools.extend(["yosys", "verilator", "make", "g++"])
for tool in tools:
    if not shutil.which(tool):
        sys.exit(f"Missing dependency: {tool}")

rtl = simulate(sources, "rtl")
expected = passing(rtl)
print(expected, flush=True)
if "--sim" in sys.argv:
    sys.exit(0)

versions = [run(tool, flag).splitlines()[0] for tool, flag in
            [("iverilog", "-V"), ("verilator", "--version"), ("yosys", "-V")]]
run("verilator", "--binary", "--timing", "--assert", "-DLOCAL_TEST",
    "--top-module", "bench", "--Mdir", build / "obj", "-j", "2",
    *sources, bench, log="compile.log")
second = run(build / "obj/Vbench", log="verilator.log")
if passing(second) != expected:
    sys.exit("Verilator summary differs from Icarus")

netlists = []
reports = []
for src in sources:
    # The HDLBits files also need to compile individually as top_module.
    name = TOP or src.stem
    top = TOP or "top_module"
    run("verilator", "--lint-only", "--top-module", top, src, log=f"{name}-lint.log")
    if not TOP:
        run("iverilog", "-g2012", "-tnull", "-s", top, src)
    net = build / (name + ".v")
    rename = "" if TOP else f"rename top_module {name};"
    report = run("yosys", "-Q", "-T", "-p",
                 f"read_verilog {src}; synth -flatten -top {top}; check -assert; "
                 f"stat; {rename} write_verilog -noattr {net}", log=name + ".log")
    stats = report.rsplit("=== ", 1)[-1].split("\n\n", 2)
    reports.append(f"{name} (flattened)\n" + stats[1].strip())
    netlists.append(net)

# Keep the RTL trace. The second Icarus invocation writes to the same dumpfile.
trace = build / "trace.vcd"
trace.replace(build / "rtl.vcd")
try:
    mapped = simulate(netlists, "netlist")
    if passing(mapped) != expected:
        sys.exit("Synthesized output differs from RTL summary")
    trace.replace(build / "netlist.vcd")
finally:
    (build / "rtl.vcd").replace(trace)

summary = "\n".join(versions + ["", "Icarus RTL", expected, "Verilator RTL", passing(second),
                                "Icarus after Yosys synthesis", passing(mapped),
                                "", "Verilator lint and Yosys check -assert passed."])
(build / "summary.txt").write_text(summary + "\n")
(build / "synthesis.txt").write_text(versions[2] + "\n\n" + "\n\n".join(reports) + "\n")
print(summary)
