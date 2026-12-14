# Mercury 48

Mercury 48 is a low-profile, wireless split keyboard based on [Jmding8's Mercury](https://github.com/jmding8/MercuryKeyboard). Each half has three staggered rows of seven keys and three thumb keys. The halves can sit together along the stepped seam or be used apart.

The prototype is designed for Kailh Choc V1 switches and two nice!nano v2-compatible nRF52840 controllers. The left half is planned as the ZMK central and connects to the computer over Bluetooth.

| What you want to do | Where to start |
| --- | --- |
| Inspect or edit the board | [KiCad projects and hardware notes](hardware/) |
| Source parts for the build | [Mercury 48 bill of materials](hardware/BOM.md) |
| Review the files for a prototype PCB order | [Fabrication files and board thicknesses](fabrication/prototype-v1.14/) |
| Set up the ZMK hardware configuration | [Matrix and GPIO assignments](hardware/README.md#matrix-for-zmk) |
| Find the original 42-key design | [Archived Mercury 42](legacy/mercury-42/) |

## Prototype status

Both logic schematics and all six boards passed KiCad checks. Prototype v1.14 moves left H3 clear of the controller notch across the logic board, plate, and base. All mounting axes and all 48 key openings have been checked for alignment. It retains the v1.13 copper-ring repairs, unplated reset locating holes, and open controller cutouts. The selected battery pack has been measured to fit, and its controller's charging current is confirmed at 100 mA. A physical build is still needed to verify the assembled stack, fit at the seam, and wireless operation. The 48-key ZMK firmware and keymap are pending. The archive contains the firmware and case files for the original 42-key keyboard.

[MIT license](LICENSE)
