# Investigation history

The goal was to boot an X99H V2.0 with the graphics card physically removed. In the original configuration the system worked with a GTX 760 and lost network access without it. The early firmware changes and bootloader experiments did not restore headless boot on their own.

The first successful boot without the card used the experimental BIOS after switching `Video` to `UEFI` and disabling CSM. The temporary diagnostics were then removed from the BIOS and OS. The cleaned image passed a normal reboot and a start after shutdown. The board also booted without the card after moving to a different system SSD. After a later long power disconnect, restoring the BIOS profile brought headless boot back.

| Document | What it covers |
|---|---|
| [Timeline](stages.md) | The changes tested, the board's response, and why some approaches were dropped. |
| [Test results](../docs/results.md) | The working configuration, the three remaining firmware changes, and what the tests covered. |
| [Building the final BIOS](../docs/build.md) | How to reproduce the tested code using a compatible SPI read from your board. |

The full experiment log, scripts, recordings, intermediate images, and raw logs are kept in the local `private-recovery/research/` directory.
