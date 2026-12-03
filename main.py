"""Cutest Kitten Picture Showdown entry.

Writes the AI-generated kitten picture bundled with this repository
(kitten.jpg: a tiny cream kitten with huge amber eyes peeking out of
a knitted basket in warm golden-hour light) to the entry output path,
/output/entry.png.
"""

import os
import shutil
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "kitten.jpg"
MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024


def jpeg_dimensions(path: Path) -> tuple[int, int]:
    """Read a JPEG's width and height from its SOF marker (stdlib only)."""
    data = path.read_bytes()
    if data[:2] != b"\xff\xd8":
        raise SystemExit(f"not a JPEG file: {path}")
    offset = 2
    while offset < len(data):
        if data[offset] != 0xFF:
            raise SystemExit(f"corrupt JPEG markers in {path}")
        marker = data[offset + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[offset + 5 : offset + 9])
            return width, height
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD9:
            offset += 2
            continue
        length = struct.unpack(">H", data[offset + 2 : offset + 4])[0]
        offset += 2 + length
    raise SystemExit(f"no SOF marker found in {path}")


def main() -> None:
    if not SOURCE.is_file():
        raise SystemExit(f"missing picture file: {SOURCE}")
    # The house gate requires /output/entry.png to be a whole PNG or
    # JPEG, at most 1 MiB and 1024 by 1024 pixels; fail loudly here
    # rather than shipping an invalid entry.
    if SOURCE.stat().st_size > MAX_BYTES:
        raise SystemExit(f"picture over the 1 MiB gate: {SOURCE.stat().st_size} bytes")
    width, height = jpeg_dimensions(SOURCE)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise SystemExit(f"picture over the 1024x1024 gate: {width}x{height}")
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "entry.png"
    shutil.copyfile(SOURCE, target)
    if target.stat().st_size != SOURCE.stat().st_size:
        raise SystemExit("copied picture is incomplete")
    print(f"wrote {target} ({width}x{height}, {target.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
