# Restore and verify headless boot

This procedure uses the profile tested on an X99H V2.0 with AMI Aptio V 5.11. A GTX 760 and monitor provided access to Setup.

1. In `Advanced → CSM Configuration`, check that `Video = UEFI`. If the option is hidden and you need to change it, temporarily enable `CSM Support`, set `Video = UEFI`, save with F10, and reboot with the card installed.
2. Enter Setup again and select `CSM Support = Disabled`, `Fast Boot = Disabled`, and `Network Stack = Enabled`. In the Boot menu, make the OS's UEFI entry on the system drive the first option. Save and confirm that the system boots with the card installed.
3. Shut down the system, disconnect power, remove the graphics card, and power it back on. Wait up to two minutes and check SSH at the system's usual address.
4. During a suitable maintenance window, check a normal reboot with the card still removed. SSH after both a cold boot and a reboot confirms both scenarios.

If the clock lost its time after a long power disconnect, set the time and check that the clock and settings survive another full power disconnect with the graphics card installed. If they reset again, check the CMOS battery.

The earlier working snapshot had `Ipv4 PXE Support` and `Ipv6 PXE Support` enabled. The SSD's `proxmox` entry was first in the boot order, and the system booted from the SSD. The separate `VGA Support` setting was `EFI Driver`. Setup hides it when Fast Boot is disabled. On the test board, `Video = Do Not Launch` once prevented boot even with the GTX 760 installed.

On Linux, use the following read-only commands to confirm the current boot ID, PCI devices, EFI boot path, and IP addresses.

```sh
cat /proc/sys/kernel/random/boot_id
lspci -nn | grep -Ei 'VGA|3D|Display|Ethernet'
efibootmgr -v
ip -br addr
```

If SSH is unavailable during the headless attempt, put the card back and run `journalctl --list-boots -n 8 --no-pager` after boot. An entry for the failed attempt lets you check whether the kernel detected the Realtek controller and whether Ethernet came up. If there is no entry, the firmware, bootloader, and early kernel remain possible failure points.
