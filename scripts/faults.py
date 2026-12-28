"""Confirm each isolated fault is rejected by the self-checking bench."""
from pathlib import Path
import subprocess
import tempfile

FAULTS = [('Disable right shift', '{serial,shift[7:1]}', 'shift'),
 ('Close the latch when enabled', 'if (gate)', 'if (!gate)'),
 ('Suppress down counting', "count - 4'd1", "count - 4'd0")]


def check(label, good, bad):
    # Compile in an isolated directory. A compiler error is never a detection.
    with tempfile.TemporaryDirectory(dir="build") as folder:
        path = Path(folder).resolve()
        (path / "build").mkdir()
        sources = []
        for src in sorted(Path("rtl").rglob("*.v")):
            sources.append(src.read_text())
        source = "\n".join(sources)
        assert source.count(good) == 1, label
        (path / "mutant.v").write_text(source.replace(good, bad))
        (path / "bench.sv").write_text(Path("tb/bench.sv").read_text())
        subprocess.run(["iverilog", "-g2012", "-DLOCAL_TEST", "-s", "bench",
                        "-o", "sim", "mutant.v", "bench.sv"], cwd=path,
                       check=True)
        test = subprocess.run(["vvp", "sim"], cwd=path, capture_output=True,
                              text=True, timeout=20)
        if test.returncode == 0 or "FATAL: bench.sv" not in test.stdout:
            raise RuntimeError(f"{label} escaped or crashed: {test.stdout}")
        diagnostic = next(line for line in test.stdout.splitlines() if line.startswith("FATAL:"))
        return f"DETECTED {label} | {diagnostic}"


Path("build").mkdir(exist_ok=True)
results = [check(*fault) for fault in FAULTS]
Path("build/faults.txt").write_text("\n".join(results) + "\n")
print(*results, sep="\n")
