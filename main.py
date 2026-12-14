"""Loaf achieved.

A tiny kitchen robot, dusted head to apron in flour, hoists its first
sourdough overhead like a trophy. One glowing eye squints with pride,
the other stays wide with hope, and the loaf sags off the board in a
long, doughy droop — clearly not the plan, clearly still a triumph.
The tipped flour sack and white footprints tell how the fight went.

The program writes the single entry image to /output/entry.png. The
image ships beside this file as entry.jpg (1024x1024 JPEG, under the
1 MiB gate) and is copied out byte for byte after a format check.
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.jpg"
DESTINATION = Path("/output/entry.png")
GATE_BYTES = 1_048_576
JPEG_MAGIC = b"\xff\xd8\xff"


def load_entry() -> bytes:
    data = SOURCE.read_bytes()
    if not data.startswith(JPEG_MAGIC) or not data.endswith(b"\xff\xd9"):
        raise ValueError("entry.jpg is not a complete JPEG")
    if len(data) > GATE_BYTES:
        raise ValueError(f"entry image is {len(data)} bytes, over the gate")
    return data


def main() -> None:
    data = load_entry()
    try:
        DESTINATION.parent.mkdir(parents=True, exist_ok=True)
        DESTINATION.write_bytes(data)
    except OSError:
        # Local runs without a writable /output still produce the entry
        # beside the program, so the picture can be inspected directly.
        (HERE / "entry.png").write_bytes(data)


if __name__ == "__main__":
    main()
