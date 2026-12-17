import sys
from math import isfinite
from pathlib import Path

bpm_start = 160

def change_value(fields, value):
    number = str(value).removesuffix(".0").encode()
    fields[1] = fields[1].replace(fields[1].strip(), number, 1)
    return b",".join(fields)


def normalize_section(lines, points):
    red, fields = points[0]
    length = float(fields[1])
    if not isfinite(length) or length <= 0:
        print(f"Invalid beat length on line {red + 1}. Skipping section.")
        return

    factor = 1.0
    while length > 60000 / bpm_start:
        length /= 2
        factor *= 2

    while length < 30000 / bpm_start:
        length *= 2
        factor /= 2

    if factor == 1:
        return

    # Check all velocities before changing anything in this section.
    changes = {}
    needs_green = True
    for i, green in points[1:]:
        if float(green[0]) == float(fields[0]):
            needs_green = False

        value = float(green[1])
        if not -1000 <= value <= -10 or not -1000 <= value * factor <= -10:
            print(f"Can't preserve velocity on line {i + 1}. Skipping section.")
            return
        changes[i] = change_value(green, value * factor)

    line = change_value(fields, length)
    if needs_green:
        if not 10 <= 100 * factor <= 1000:
            print(f"Can't preserve velocity on line {red + 1}. Skipping section.")
            return

        # A red line resets velocity unless a green line starts at the same time.
        fields[6] = fields[6].replace(b"1", b"0")
        green = change_value(fields, -100 * factor)
        if not line.endswith((b"\r", b"\n")):
            line += b"\n"
        line += green

    lines[red] = line
    for i, line in changes.items():
        lines[i] = line


def normalize_map(data):
    lines = data.splitlines(keepends=True)
    points = []
    in_timing = False

    for i, line in enumerate(lines):
        line = line.strip()
        if not in_timing:
            in_timing = line.removeprefix(b"\xef\xbb\xbf") == b"[TimingPoints]"
            continue

        if line.startswith(b"["):
            break
        if not line or line.startswith(b"//"):
            continue

        fields = lines[i].split(b",")
        if len(fields) < 7 or fields[6].strip() not in (b"0", b"1"):
            print(f"Unknown timing format on line {i + 1}. Map unchanged.")
            return data

        if fields[6].strip() == b"1":
            if points:
                normalize_section(lines, points)
            points = []
        elif not points:
            continue

        points.append((i, fields))

    if points:
        normalize_section(lines, points)
    else:
        print("No red timing points found.")

    return b"".join(lines)


def main():
    if len(sys.argv) not in (2, 3):
        print("Usage: python normalize_osu.py input.osu [output.osu]")
        return

    source = Path(sys.argv[1])
    output = Path(sys.argv[2]) if len(sys.argv) == 3 else source.with_stem(source.stem + "_normalized")

    try:
        data = source.read_bytes()
        result = normalize_map(data)
        if result == data and source.resolve() == output.resolve():
            print("No changes.")
            return

        output.write_bytes(result)
        print(f"Saved {output}")
    except ValueError:
        print("Invalid timing value. Map unchanged.")
    except OSError as error:
        print(error)


if __name__ == "__main__":
    main()
