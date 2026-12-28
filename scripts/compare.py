"""Compare settled output transitions in the two Icarus VCDs, in picoseconds."""
from itertools import zip_longest
from pathlib import Path

OUTPUTS = "latched dff tff held shift count".split()
START_PS = 5000


def read_trace(path):
    changes = {name: {} for name in OUTPUTS}
    codes = {}
    tick = depth = 0
    scale = None
    with path.open() as file:
        for line in file:
            if line.startswith("$timescale"):
                scale = (line.split("$timescale")[1].strip() or next(file)).split()[0]
            elif line.startswith("$scope "):
                depth += 1
            elif line.startswith("$upscope"):
                depth -= 1
            elif depth == 1 and line.startswith("$var "):
                _, _, width, code, name, *_ = line.split()
                if name in changes:
                    codes[code] = name, int(width)
            elif line.startswith("#"):
                tick = int(line[1:])
            elif line[0] in "b01xz":
                value, code = line[1:].split() if line[0] == "b" else (line[0], line[1:].strip())
                if code in codes:
                    name, width = codes[code]
                    pad = value[0] if value[0] in "xz" else "0"
                    # Retain the last value in each time slot, including unknown bits.
                    changes[name][max(tick, START_PS)] = value.rjust(width, pad)
    if scale != "1ps" or tick <= START_PS:
        raise ValueError(f"Invalid trace duration or timescale in {path}")
    for name in OUTPUTS:
        if START_PS not in changes[name]:
            raise ValueError(f"Missing initial {name} in {path}")
    return tick, changes


def transitions(changes):
    previous = None
    for time, value in changes.items():
        if value != previous:
            yield time, value
            previous = value


def compare(source, mapped):
    end, rtl = read_trace(source)
    stop, gates = read_trace(mapped)
    if end != stop:
        raise ValueError(f"Trace durations differ ({end} vs {stop} ps)")
    for name in OUTPUTS:
        for a, b in zip_longest(transitions(rtl[name]), transitions(gates[name])):
            if a != b:
                raise ValueError(f"{name} first unequal (ps, bits): RTL {a}, netlist {b}")
    return f"PASS {len(OUTPUTS)} outputs matched from {START_PS} to {end} ps"


if __name__ == "__main__":
    result = compare(Path("build/trace.vcd"), Path("build/netlist.vcd"))
    Path("build/comparison.txt").write_text(result + "\n")
    print(result)
