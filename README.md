# X99H V2.0 headless boot

BIOS patcher for booting an X99H V2.0 motherboard with the graphics card physically removed. It builds an image from two matching SPI reads of your board and preserves its NVRAM, Flash Descriptor, and Intel ME region. The compatibility check accepts the exact factory build of AMI Aptio V 5.11 used in testing. The board label and BIOS version alone are insufficient to establish a match.

[Русская версия](README.ru.md)

Cold boot and normal reboot without a GPU were confirmed on one X99H V2.0. The patcher reproduces the tested BIOS code byte for byte. Other boards have yet to be tested. Proxmox VE was the test OS. The patcher works on firmware images independently of the installed OS.

Try these settings on the stock BIOS first. The project did not test this exact profile on unmodified firmware. If the board boots without a GPU with these settings, no firmware update is needed.

| BIOS setting | Tested value |
|---|---|
| Fast Boot | Disabled |
| Advanced → CSM Configuration → Video | UEFI |
| Advanced → CSM Configuration → CSM Support | Disabled |
| Network Stack Configuration → Network Stack | Enabled |
| Boot Option #1 | The OS's UEFI entry on the system drive |

Confirm that the OS boots in UEFI mode before removing the GPU. If disabling CSM hides the `Video` option, follow the order in the [setup guide](docs/recovery.md). UEFI Network Stack was enabled in the known working profile. Its effect on boot was not tested in isolation.

The test system used an X99H V2.0 with Intel B85, a Xeon E5-2680 v4 without integrated graphics, and four DDR4 modules. Proxmox reported about 31 GiB of RAM. A GTX 760 provided access to Setup. Removing it changed the PCI address of the Realtek Ethernet controller, so the OS pinned the interface name by MAC address.

- [Check compatibility and build an image](docs/build.md)
- [Restore the BIOS settings and verify headless boot](docs/recovery.md)
- [Firmware baseline and checksums](firmware/README.md)
- [Experiment history](history/README.md)

**Before patching or flashing, make two independent full 16 MiB SPI reads from your own board.** Confirm that they match byte for byte and keep a verified copy on a separate drive. You may need the exact original image to recover the board. [Backup and build instructions](docs/build.md)
