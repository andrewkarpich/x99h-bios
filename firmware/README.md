# X99H V2.0 firmware baseline

The project uses two independent SPI reads taken from the test X99H V2.0 before any changes. They matched byte for byte. The board uses AMI Aptio V 5.11 dated October 27, 2023, Intel B85, and a 16 MiB SPI chip.

| Data | Range in the full SPI image | SHA-256 |
|---|---|---|
| Flash Descriptor checked by the patcher | `0x000000–0x000fff` | `909aa219b91aa7b28fc1dea9f4b3ce1d8848cc40653f2d5bcd419d233cdca1ed` |
| Stock BIOS code checked by the patcher | `0x880000–0xffffff` | `e23e54dbd5018c5ee12e56430d492f37eecb55441771628f1d4c21618d91b69d` |
| Patched BIOS code | `0x880000–0xffffff` | `ecc8f636b93c4cc1594110009b2422fb5e56f9567465c22c4eaca6bb5bcacfca` |

Both the full SPI image and the BIOS region contain board-specific NVRAM. Original reads are kept locally in `private-recovery/stock/`. Owners of other boards should save their own reads for building and recovery. The patcher checks their Flash Descriptor and stock code to determine compatibility. [Build an image from your own SPI reads](../docs/build.md)
