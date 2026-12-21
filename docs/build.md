# Check compatibility and build a BIOS image

You need Python 3 with the `lzma` module and two independent full 16 MiB SPI reads from the same board. Take both reads before patching or flashing. Confirm that they match byte for byte and keep a verified copy on a separate drive. The original reads contain board-specific settings and may be needed for recovery with a programmer.

```sh
cmp spi-read-1.bin spi-read-2.bin && sha256sum spi-read-1.bin spi-read-2.bin
```

The test board was read with flashrom 1.4.0 using `internal:ich_spi_mode=hwseq`. The available read method depends on the board and SPI access. Consult your hardware documentation and the [flashrom manual](https://manpages.debian.org/trixie/flashrom/flashrom.8.en.html).

Run the compatibility check from the repository root.

```sh
python3 build_headless.py spi-read-1.bin spi-read-2.bin
```

The script compares the reads, checks the SHA-256 hashes of the Flash Descriptor and stock BIOS code, then verifies that the rebuilt code matches the tested reference. It stops on a mismatch. Different builds can show the same `5.11` version in Setup.

To save the result, specify a new output file.

```sh
python3 build_headless.py spi-read-1.bin spi-read-2.bin --output headless-local.bin
```

Keep the output locally with the original reads and the reported SHA-256. The full image hash depends on the data from your board. The SHA-256 of the code region from `0x880000` through the end of the image must match the tested reference, `ecc8f636b93c4cc1594110009b2422fb5e56f9567465c22c4eaca6bb5bcacfca`.

## Installation on a compatible board

The patcher produces a file offline. Before flashing, make sure you can restore the original SPI contents if the board fails to POST. Without a tested recovery method for your board, stop after checking the BIOS settings and offline compatibility.

On the test board, flashrom used the Intel Flash Descriptor to select the BIOS region only (`--ifd -i bios`). Before writing, the current BIOS was checked against the source read. The write was followed by a separate verification and a full SPI readback comparison. Confirm that your board supports the method before using it. See the [flashrom manual for region selection and verification](https://manpages.debian.org/trixie/flashrom/flashrom.8.en.html).

After flashing, apply the [tested BIOS settings](recovery.md), confirm that the system boots with the GPU, then try a cold boot with the card removed. The confirmed hardware result is from one board. An offline code match establishes image compatibility. Successful boot on another board still requires a hardware test.
