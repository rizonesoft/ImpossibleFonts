# Desktop verification of the Windows font pack

The pack under test is system tree `f27c41f3123180009ead0665941cc5f693d9c7d8`. Run `python3 tools/windows_fonts.py check` in the committed checkout on WSL with the pack dependencies, an interactive Windows desktop and 64-bit Windows Python 3.13 or later on PATH. Leave the registry file untouched. The verifier checks the committed inventory twice and requires all four original names Arial, Segoe UI, Courier New and Times New Roman. Windows enumerated 69 of the 80 source names. Coexistence with the other 11 is untested.

The desktop worker loads the verified files for its process only. GDI reads each selected file back, including the collection and individual name table for regional faces. DirectWrite selects from a private collection by family, weight, width and italic or oblique slope and rejects simulations. Each of the 29 complete four-style groups was selected by family and style. Titanium 1.001 returned Regular under all four GDI requests. Filling only the shared PANOSE classification in Regular restored the three other files. Their outlines, layout, hinting and widths remain unchanged.

The Windows EDIT control uses the selected GDI font in a hidden desktop window. It renders Hamburg where available, otherwise a sequence from the face's own mapping. The comparison uses its character positions. The extra Neodymium sample AgTy 123 compares the control with DrawTextW for the complete line. Drawing isolated digits produced different ink in Neodymium JP Bold. No claim is made for isolated digit runs. The check covers applications with private registration. System-wide discovery, automatic substitution, persistent installation and arbitrary document pagination are outside this test.

## Ink and clipping

At 48 pixels per em, 28,523 mapped outline positions extend past Windows line metrics. The GDI probe draws those glyph indices without smoothing against a white background in a 256 pixel square at baseline 128. For each affected face a temporary private comparison copy has a distinct name and two em of space above and below the baseline. The probe checks every table except name, head and OS/2 for byte equality and compares the padded raster with the actual one. Any lost ink inside the line fails. [Clipped characters](clipped.json) lists all 21,600 observed losses by file, zero-based face index and Unicode or symbol code. The list covers 225 faces and 1,717 distinct codes. Results depend on size and rasterizer. Combining marks tested by themselves can behave differently in shaped text.

DirectWrite draws each line and each risk glyph on a bitmap target at one pixel per DIP and checks its returned black box against the target edges. It also compares the complete rendered pixels of every risk glyph with a second rendering from the expanded in-memory reference, rejecting even partial loss inside the bounding rectangle. GDI verifies the Bismuth FON separately against all 2,560 bitmap cells. No DirectWrite bitmap font support is claimed.

| Family | GDI faces | DirectWrite faces | GDI losses |
| --- | ---: | ---: | ---: |
| argon | 8 | 8 | 1603 |
| argon-narrow | 4 | 4 | 196 |
| argon-rounded | 4 | 4 | 568 |
| barium | 15 | 15 | 219 |
| bismuth | 20 | 10 | 0 |
| boron | 4 | 4 | 367 |
| calcium | 4 | 4 | 0 |
| carbon | 4 | 4 | 27 |
| cerium | 4 | 4 | 440 |
| cesium | 4 | 4 | 542 |
| cobalt-mono | 4 | 4 | 979 |
| copper | 6 | 6 | 12 |
| francium | 10 | 10 | 535 |
| germanium | 8 | 8 | 1892 |
| gold | 10 | 10 | 296 |
| indium | 36 | 36 | 0 |
| iodine | 1 | 1 | 0 |
| iridium | 1 | 1 | 204 |
| lutetium-mono | 4 | 4 | 3347 |
| manganese-math | 1 | 1 | 0 |
| molybdenum | 1 | 1 | 0 |
| neodymium | 40 | 40 | 110 |
| neon | 1 | 1 | 0 |
| nickel-mono | 16 | 16 | 588 |
| platinum | 4 | 4 | 89 |
| rhodium-web | 1 | 1 | 0 |
| selenium-ui | 10 | 10 | 0 |
| silicon | 36 | 36 | 61 |
| sulfur-symbol | 1 | 1 | 0 |
| tellurium-mono | 10 | 10 | 1522 |
| terbium | 18 | 18 | 2860 |
| thallium | 4 | 4 | 367 |
| titanium | 4 | 4 | 423 |
| tungsten-dings | 3 | 3 | 0 |
| vanadium | 9 | 9 | 4353 |

## Failure and recovery

Use the same command with one of these controls. Each must exit 1 with its own diagnostic and an unchanged Windows inventory. Run the clean command again to verify recovery. A Windows guard serializes runs and compares independent snapshots of the user and machine font inventories and registry values. Machine files are identified by their file IDs, sizes, timestamps and attributes. The supervisor locks each copy for reading. It records the directory and copy identities and hashes in owned.json and deletes only its own files after the desktop job exits. The guard recovers a failed supervisor from that record. A replaced file or incomplete record is preserved and reported. No persistent installation or registry repair is required.

| Control | Observed result |
| --- | --- |
| `--control crash` | Exit 44 after registering two files |
| `--control hang` | Job timeout during rendering |
| `--control stall` | Exit 45 during cleanup |
| `--control sharing` | Windows error 32 during cleanup, later copies removed and the held copy retried |
| `--control missing` | Arial substituted for the omitted Titanium family and rejected |
| `--control supervisor` | Supervisor exit 46 after staging, outer guard recovered the copies |
| `--control competitor` | Parent registration still selected after the child removed its own copy |

The clean retry matched all targets, strikes and faces. The probes use private copies of open fonts only. The installed family inventory and registry snapshots stay on the host.
