"""Loaf achieved, take nine — melting-trophy droop, flour handprint.

A tiny kitchen robot hoists its first sourdough overhead with both arms,
and the trophy is winning. The board tilts steeply toward the loaf's heavy
side; the fully baked, hilariously lopsided loaf bulges and sags past the
low edge, sliding toward a fall. The robot leans its whole body the other
way to counterbalance, one foot planted, the other kicked up in the air,
apron swinging, flour bursting off the board. Flour dusts its face screen,
head, and blue apron — it clearly lost a fight with the sack tipped over
beside it. One glowing amber eye squints shut with pride; the other stays
wide open with hope, mouth open in a triumphant grin while steam curls
off the fresh loaf — thrilled, not scared, by its own near-disaster.

Charm first: the hopeful face is the focal point. Comedy second: tilting
board, sagging loaf, counterbalance lean, and flour burst land as one
punchline, the loaf's heavy side drooping past the board like a melting
trophy and a flour handprint stamped on the apron. Clarity always:
robot and loaf fill the frame edge to edge, readable at any thumbnail
size, with a cosy kitchen — window, shelf jars, checked towel, stand
mixer — softly blurred behind them.

The program writes the single entry image to /output/entry.png. The image
ships beside this file as entry.jpg (1024x1024 JPEG, under the 1 MiB gate)
and is copied out byte for byte after the gate checks below pass: complete
JPEG framing, size ceiling, and exact 1024x1024 dimensions read from the
JPEG start-of-frame segment.
"""

import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.jpg"
DESTINATION = Path("/output/entry.png")
GATE_BYTES = 1_048_576
GATE_PIXELS = 1024
JPEG_MAGIC = b"\xff\xd8\xff"
# Start-of-frame markers that carry dimensions (baseline/extended/progressive).
SOF_MARKERS = {0xC0, 0xC1, 0xC2}


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Read (width, height) from the first JPEG start-of-frame segment."""
    pos = 2  # skip SOI
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("entry.jpg: malformed JPEG segment")
        marker = data[pos + 1]
        if marker in SOF_MARKERS:
            if pos + 9 > len(data):
                raise ValueError("entry.jpg: truncated start-of-frame segment")
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            if width == 0 or height == 0:
                raise ValueError("entry.jpg: zero dimension in start-of-frame")
            return width, height
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2  # standalone markers carry no length
            continue
        (length,) = struct.unpack(">H", data[pos + 2 : pos + 4])
        pos += 2 + length
    raise ValueError("entry.jpg: no start-of-frame segment found")


def load_entry() -> bytes:
    data = SOURCE.read_bytes()
    if not data.startswith(JPEG_MAGIC) or not data.endswith(b"\xff\xd9"):
        raise ValueError("entry.jpg is not a complete JPEG")
    if len(data) > GATE_BYTES:
        raise ValueError(f"entry image is {len(data)} bytes, over the gate")
    width, height = jpeg_dimensions(data)
    if (width, height) != (GATE_PIXELS, GATE_PIXELS):
        raise ValueError(f"entry image is {width}x{height}, gate wants 1024x1024")
    return data


def write_atomically(target: Path, data: bytes) -> None:
    """Write via a sibling temp file so a reader never sees a partial image."""
    tmp = target.with_suffix(target.suffix + ".tmp")
    tmp.write_bytes(data)
    tmp.replace(target)


def main() -> None:
    data = load_entry()
    try:
        DESTINATION.parent.mkdir(parents=True, exist_ok=True)
        write_atomically(DESTINATION, data)
    except OSError:
        # Local runs without a writable /output still produce the entry
        # beside the program, so the picture can be inspected directly.
        write_atomically(HERE / "entry.png", data)


if __name__ == "__main__":
    main()
