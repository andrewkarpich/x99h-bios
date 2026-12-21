# Experiment timeline

| Stage | What we tested | Result |
|---|---|---|
| Stock BIOS | Boots with and without a GTX 760, followed by checks of BIOS settings and peripherals. | The OS and network worked with the card installed. Five long beeps occurred without it, but the sound alone could not identify where boot stopped. |
| Stage 1 | Changed `EFI_UNSUPPORTED` handling in AMITSE BootFlow. | The board still failed to boot without a GPU. |
| Stages 2–6 | Examined StatusCodeDxe, UART, ConSplitter, and BDS. Stage 5 tested a bypass of diagnostic UART output on the board. | The problem persisted without a GPU. The ordinary UART path alone did not explain the failure. |
| Stage 7 | Prototyped a software ConOut in an offline build. | The prototype could not fit back into the original slot with the required checks. It was never flashed. |
| Stage 8 and GRUB tests | Tried a diagnostic EFI driver and application, GRUB console modes, and an audio marker. | The test EFI files did not reliably demonstrate execution on the board. The GRUB settings did not restore headless boot. |
| Stage 9 | Suppressed the ConSplitter `No ConOut` report when there was no physical console. | The five long beeps stopped. Network access still failed to appear without the GPU. |
| Stage 10A and later markers | Used audio markers in BDS and AMITSE to compare progress with and without a GPU. | The markers narrowed the investigation. An absent tone could not identify the precise point of failure. |
| First working boot | On the experimental BIOS, set and saved `Video = UEFI`, then disabled CSM and removed the GTX 760. | The network and OS became reachable. Both a reboot and a start after shutdown succeeded without the GPU. |
| Final BIOS cleanup | Removed the audio markers, BDS reordering, and temporary OS diagnostics. | The flash verified successfully, and both headless boot scenarios passed. AMITSE, StatusCodeDxe, and ConSplitter changes remained. |
| System SSD swap | Tested the existing UEFI boot path on another SSD and checked the network interface name with the GPU removed. | The Realtek controller changed PCI address. Naming the interface by MAC preserved network access. |
| Recovery after a long power disconnect | Restored the working BIOS settings. | The owner reported a successful cold boot. Network Stack was enabled in the earlier working snapshot. Its effect was not tested separately. |
| Patcher preparation | Rebuilt the final BIOS code from a stock SPI read while preserving the input NVRAM. | The code region matched the hardware-tested image byte for byte. Other boards have yet to be tested. |

Whether the three remaining changes are necessary with the working Setup profile is still unknown. Start by trying the settings on the stock BIOS. [Setup procedure](../docs/recovery.md)
