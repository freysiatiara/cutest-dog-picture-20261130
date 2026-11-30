"""Cutest Dog Picture Showdown entry.

Reads the AI-generated picture (dog.png) that sits next to this script and
writes its exact bytes to the entry output path. Standard library only.
"""

import os
import struct
import sys
import zlib

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024
IEND_CRC = 0xAE426082  # CRC32 of the ASCII bytes "IEND"


def _script_dir():
    return os.path.dirname(os.path.abspath(__file__))


def _read_picture():
    path = os.path.join(_script_dir(), "dog.png")
    with open(path, "rb") as handle:
        return handle.read()


def _check_png(data):
    if len(data) > MAX_BYTES:
        raise ValueError("picture is larger than 1 MiB")
    if len(data) < 8 or data[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file")
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise ValueError("missing IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise ValueError("picture is larger than 1024x1024")
    if width == 0 or height == 0:
        raise ValueError("picture has a zero dimension")
    # The IHDR chunk's stored CRC must match the CRC32 of its type plus
    # its 13 data bytes; a mismatch means the header was corrupted.
    ihdr_crc = zlib.crc32(b"IHDR" + data[16:29]) & 0xFFFFFFFF
    stored_crc = struct.unpack(">I", data[29:33])[0]
    if stored_crc != ihdr_crc:
        raise ValueError("IHDR chunk CRC mismatch")
    # The file must end with a well-formed IEND chunk: 4 zero length bytes,
    # the chunk type "IEND", and the CRC of "IEND".
    if len(data) < 12 or data[-12:] != b"\x00\x00\x00\x00IEND" + struct.pack(
        ">I", IEND_CRC
    ):
        raise ValueError("missing or malformed trailing IEND chunk")


def _output_path():
    direct = os.environ.get("ENTRY_OUTPUT")
    if direct:
        return direct
    for key in ("OUTPUT_DIR", "MAKEFUN_OUTPUT_DIR"):
        directory = os.environ.get(key)
        if directory:
            return os.path.join(directory, "entry.png")
    return "/output/entry.png"


def main():
    data = _read_picture()
    _check_png(data)
    target = _output_path()
    parent = os.path.dirname(target)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(target, "wb") as handle:
        handle.write(data)
    os.chmod(target, 0o644)
    return 0


if __name__ == "__main__":
    sys.exit(main())
