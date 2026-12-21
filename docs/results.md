# Test results

| Observation | Result |
|---|---|
| Original configuration | Proxmox booted with a GTX 760. SSH stayed unavailable with the card removed. |
| BIOS and GRUB diagnostics | They narrowed the investigation. The early changes did not restore headless boot by themselves. |
| `Video = UEFI` and CSM disabled | With this profile on the experimental BIOS, the board booted without a GPU and SSH became available. |
| Cleanup | A normal reboot and a start after shutdown succeeded without a GPU after removing temporary diagnostics. Three earlier changes remained in the BIOS. |
| System SSD moved from another machine | The SSD had booted in Legacy mode on the other machine. The X99H booted it through the existing UEFI shim. Naming the network interface by MAC kept its name stable when the PCI address changed. |
| Failure after a long power disconnect | The clock lost its time. A cold boot without a GPU succeeded again after restoring the BIOS settings, as reported by the owner. UEFI Network Stack was enabled in the earlier working snapshot and disabled in the factory defaults. |

Headless boots succeeded on Proxmox kernels `7.0.14-26-pve` and `7.0.14-28-pve`. Logs from two short December attempts with the GTX 760 installed showed Proxmox services starting. The logs ended before Ethernet usually came up in successful attempts. The tests did not establish a dependency on an HDMI connection.

The tested BIOS retains three changes: altered `EFI_UNSUPPORTED` handling in AMITSE BootFlow, a bypass of diagnostic UART output in StatusCodeDxe, and suppression of the `No ConOut` report in ConSplitter. The temporary audio markers and BDS reordering were removed. The diagnostic EFI applications and GRUB test settings were also removed.

Tests covered one board with the recorded settings. They did not isolate the effect of each remaining change, UEFI Network Stack, or PXE. Both the stock and cleaned images report the same DMI string, `BIOS 5.11 10/27/2023`.

Offline verification confirmed that the patcher's output matches the hardware-tested BIOS byte for byte from `0x880000` through the end of the image. The input Flash Descriptor, Intel ME region, and NVRAM are preserved. Tests confirmed rejection of mismatched SPI reads, an unexpected descriptor or BIOS baseline, a wrong image size, and an existing output file.
