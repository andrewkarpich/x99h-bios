#!/usr/bin/env python3
"""Reproduce the tested X99H V2.0 BIOS code from a matching private SPI dump."""

import argparse
from hashlib import sha256
import lzma
import os
from pathlib import Path
import tempfile


SPI_SIZE = 0x1000000
CODE_START = 0x880000
DESCRIPTOR_SHA256 = "909aa219b91aa7b28fc1dea9f4b3ce1d8848cc40653f2d5bcd419d233cdca1ed"
STOCK_CODE_SHA256 = "e23e54dbd5018c5ee12e56430d492f37eecb55441771628f1d4c21618d91b69d"
PATCHED_CODE_SHA256 = "ecc8f636b93c4cc1594110009b2422fb5e56f9567465c22c4eaca6bb5bcacfca"


def u24(data):
    return int.from_bytes(data, "little")


def update_size(header, offset, size):
    header[offset:offset + 3] = size.to_bytes(3, "little")


def fix_ffs_checksum(header):
    header[16] = 0
    header[16] = (-sum(header) + header[17] + header[23]) % 256


def patch_slot(slot, section_offset, pe_offset, old_byte, new_byte, nice_len,
               *, keep_size=False, pad_file=False):
    file_size = u24(slot[20:23])
    guided_header = bytearray(slot[section_offset:section_offset + 24])
    compressed = slot[section_offset + 24:file_size]
    decoded = bytearray(lzma.decompress(compressed))
    # The first decoded section is a PE32, whose four-byte header precedes the PE.
    byte_offset = 4 + pe_offset
    if decoded[3] != 0x10 or byte_offset >= u24(decoded[:3]):
        raise ValueError("Unexpected PE section layout")
    if decoded[byte_offset] != old_byte:
        raise ValueError("Unexpected original instruction byte")
    decoded[byte_offset] = new_byte

    filters = [{
        "id": lzma.FILTER_LZMA1,
        "dict_size": 0x1000000,
        "lc": 3,
        "lp": 0,
        "pb": 2,
        "mode": lzma.MODE_NORMAL,
        "mf": lzma.MF_BT4,
        "nice_len": nice_len,
    }]
    stream = lzma.compress(decoded, format=lzma.FORMAT_ALONE, filters=filters)
    stream = stream[:5] + len(decoded).to_bytes(8, "little") + stream[13:]
    if keep_size:
        # The tested AMITSE stream retains its section size with erased-byte padding.
        if len(stream) > len(compressed):
            raise ValueError("Compressed AMITSE exceeds its original section")
        stream = stream.ljust(len(compressed), b"\xff")

    update_size(guided_header, 0, len(guided_header) + len(stream))
    body = slot[24:section_offset] + guided_header + stream
    header = bytearray(slot[:24])
    update_size(header, 20, len(header) + len(body))
    fix_ffs_checksum(header)
    updated = header + body
    if pad_file:
        aligned = (len(updated) + 7) & ~7
        free = len(slot) - aligned
        if free < 24:
            raise ValueError("No room for the original layout's padding file")
        pad = bytearray(b"\xff" * 16 + bytes([0, 0xAA, 0xF0, 0, 0, 0, 0, header[23]]))
        update_size(pad, 20, free)
        fix_ffs_checksum(pad)
        updated = updated.ljust(aligned, b"\xff") + pad
    if len(updated) > len(slot):
        raise ValueError("Rebuilt file exceeds the original slot")
    return updated.ljust(len(slot), b"\xff")


def build(stock):
    if len(stock) != SPI_SIZE:
        raise ValueError("Expected a complete 16 MiB SPI dump")
    if sha256(stock[:0x1000]).hexdigest() != DESCRIPTOR_SHA256:
        raise ValueError("Flash descriptor differs from the tested X99H layout")
    if sha256(stock[CODE_START:]).hexdigest() != STOCK_CODE_SHA256:
        raise ValueError("Original BIOS code differs from the tested build")

    patched = bytearray(stock)
    # The stock hash above fixes every original FFS header and section offset.
    # ConSplitter
    start, end = 0x947508, 0x949F78
    patched[start:end] = patch_slot(
        stock[start:end], 0x18, 0x11CF, 0x05, 0x20, 48
    )
    # StatusCodeDxe
    start, end = 0x9F0A38, 0x9F3398
    patched[start:end] = patch_slot(
        stock[start:end], 0x30, 0x2AF1, 0x84, 0x81, 24, pad_file=True
    )
    # AMITSE
    start, end = 0xA79BF8, 0xA9C8B0
    patched[start:end] = patch_slot(
        stock[start:end], 0x18, 0x90AA, 0x75, 0xEB, 64, keep_size=True
    )
    if patched[:CODE_START] != stock[:CODE_START]:
        raise ValueError("Descriptor, ME or NVRAM changed")
    if sha256(patched[CODE_START:]).hexdigest() != PATCHED_CODE_SHA256:
        raise ValueError("The rebuilt BIOS code differs from the hardware-tested reference")
    return patched


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first_read", type=Path)
    parser.add_argument("second_read", type=Path, help="an independent read of the same chip")
    parser.add_argument("--output", type=Path, help="optional new image file; never overwritten")
    args = parser.parse_args()
    try:
        if args.first_read.samefile(args.second_read):
            raise ValueError("Supply two independently captured files")
        stock = args.first_read.read_bytes()
        if stock != args.second_read.read_bytes():
            raise ValueError("The two SPI reads differ")
        patched = build(stock)
        if args.output is not None:
            save_new_image(args.output, patched)
            print(f"Output SHA-256: {sha256(patched).hexdigest()}")
        print(f"Compatible baseline. Rebuilt BIOS code SHA-256: {PATCHED_CODE_SHA256}")
    except (OSError, ValueError, lzma.LZMAError) as error:
        parser.exit(1, f"Stopped: {error}\n")


def save_new_image(path, data):
    # Publish a complete, private file without replacing an existing path.
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".x99h-") as output:
        output.write(data)
        output.flush()
        os.fsync(output.fileno())
        os.link(output.name, path)


if __name__ == "__main__":
    main()
