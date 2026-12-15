# Logic-board manufacturing panel

Open [logic-top-to-top.kicad_pro](logic-top-to-top.kicad_pro) in KiCad 9. The panel combines only the logic boards, top-to-top with a 2 mm routed gap and four mouse-bite tabs. The right board is rotated 180°, without mirroring.

[Fabrication files, previews, matching power-switch spacing, assembly sequence and validation](../../fabrication/prototype-v1.17/)

Edit the individual source boards, then regenerate with `../panelize_logic.py`; do not independently reroute the derived panel. [logic-top-to-top.json](logic-top-to-top.json) records source hashes, rigid transforms, and the reference mapping. Left/right circuits have separate net namespaces. Right H1–H8 become hidden panel references H9–H16; all other references retain their source names.

There is no panel schematic. Use each half's source schematic and the geometric/connectivity comparison in `../verify_panel.py`. The only panel-specific DRC exception is the SW51/SW52 courtyard overlap: these power switches must be installed after depanelization. Diodes are the only parts included in the panel assembly BOM and placement file.
