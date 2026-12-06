#!/usr/bin/env python3
"""Validate and copy the news-image entry.

Reads ``entry.png`` from this script's own directory, checks that it is a
well-formed PNG or JPEG of exactly 1024x1024 pixels and no larger than
1 MiB, then copies it byte-for-byte to ``$MAKEFUN_OUTPUT_DIR/entry.png``
(or ``/output/entry.png`` when that variable is unset).

The copy is deterministic: the output is an exact byte copy of the input,
so repeated runs always produce identical bytes.

Exit status is 0 on success and non-zero on any validation failure, with
the reason printed to stderr.
"""

import os
import shutil
import struct
import sys
import zlib

MAX_BYTES = 1_048_576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"


def fail(message):
    print("error: " + message, file=sys.stderr)
    sys.exit(1)


def check_png(data):
    """Validate a PNG: chunk CRCs from IHDR through IEND, size 1024x1024."""
    if len(data) < 8 + 25:  # signature + IHDR chunk + IEND chunk
        fail("PNG file is too short to hold IHDR and IEND chunks")

    pos = 8
    seen_ihdr = False
    seen_iend = False
    width = height = None

    while pos < len(data):
        if pos + 8 > len(data):
            fail("PNG truncated inside a chunk header")
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        chunk_type = data[pos + 4:pos + 8]
        chunk_end = pos + 8 + length + 4
        if chunk_end > len(data):
            fail("PNG truncated inside chunk %r" % chunk_type.decode("latin-1"))
        chunk_data = data[pos + 8:pos + 8 + length]
        stored_crc = struct.unpack(">I", data[pos + 8 + length:chunk_end])[0]
        actual_crc = zlib.crc32(chunk_type + chunk_data) & 0xFFFFFFFF
        if actual_crc != stored_crc:
            fail("PNG chunk %r has a bad CRC" % chunk_type.decode("latin-1"))

        if not seen_ihdr:
            if chunk_type != b"IHDR":
                fail("PNG first chunk is not IHDR")
            seen_ihdr = True
            if length != 13:
                fail("PNG IHDR chunk has the wrong length")
            width, height = struct.unpack(">II", chunk_data[:8])
            if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
                fail("PNG is %dx%d, expected %dx%d"
                     % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT))

        if chunk_type == b"IEND":
            if length != 0:
                fail("PNG IEND chunk must be empty")
            if chunk_end != len(data):
                fail("PNG has trailing data after IEND")
            seen_iend = True
            break

        pos = chunk_end

    if not seen_ihdr:
        fail("PNG has no IHDR chunk")
    if not seen_iend:
        fail("PNG has no IEND chunk")


def check_jpeg(data):
    """Validate a JPEG: segment walk to the EOI marker, size 1024x1024."""
    if data[-2:] != b"\xff\xd9":
        fail("JPEG does not end with the EOI marker")

    pos = 2  # after SOI
    width = height = None
    seen_sof = False

    while pos < len(data):
        if data[pos] != 0xFF:
            fail("JPEG segment at offset %d does not start with 0xFF" % pos)
        marker = data[pos + 1]
        pos += 2
        if marker == 0xD9:  # EOI
            if pos != len(data):
                fail("JPEG has trailing data after EOI")
            break
        if marker == 0xD8 or marker == 0x01 or 0xD0 <= marker <= 0xD7:
            continue  # standalone markers have no length field
        if pos + 2 > len(data):
            fail("JPEG truncated inside a segment length")
        seg_len = struct.unpack(">H", data[pos:pos + 2])[0]
        if seg_len < 2 or pos + seg_len > len(data):
            fail("JPEG segment 0x%02X has an invalid length" % marker)
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0 / SOF1 / SOF2
            if seg_len < 7:
                fail("JPEG SOF segment is too short")
            height, width = struct.unpack(
                ">HH", data[pos + 3:pos + 7])
            seen_sof = True
        if marker == 0xDA:  # SOS: entropy-coded scan data follows
            # A literal 0xFF inside scan data is stuffed as 0xFF00, so
            # the first 0xFFD9 after the scan header is the real EOI.
            scan_start = pos + seg_len
            eoi = data.find(b"\xff\xd9", scan_start)
            if eoi == -1:
                fail("JPEG scan data has no EOI marker")
            if eoi + 2 != len(data):
                fail("JPEG has trailing data after EOI")
            pos = len(data)
            break
        pos += seg_len
    else:
        fail("JPEG has no EOI marker")

    if not seen_sof:
        fail("JPEG has no SOF segment")
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail("JPEG is %dx%d, expected %dx%d"
             % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT))


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")

    try:
        with open(source, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        fail("cannot read entry.png: %s" % exc)

    if len(data) > MAX_BYTES:
        fail("entry.png is %d bytes, over the 1 MiB limit" % len(data))

    if data[:8] == PNG_MAGIC:
        check_png(data)
    elif data[:3] == JPEG_MAGIC:
        check_jpeg(data)
    else:
        fail("entry.png is neither PNG nor JPEG (unrecognised magic bytes)")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        fail("cannot create output directory %s: %s" % (out_dir, exc))
    destination = os.path.join(out_dir, "entry.png")
    try:
        shutil.copyfile(source, destination)
    except OSError as exc:
        fail("cannot write %s: %s" % (destination, exc))

    print("wrote %s (%d bytes, %dx%d)"
          % (destination, len(data), EXPECTED_WIDTH, EXPECTED_HEIGHT))


if __name__ == "__main__":
    main()
