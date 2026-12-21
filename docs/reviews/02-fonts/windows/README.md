# Desktop verification of the Windows font pack

The original section 7 pack used system tree `f27c41f3123180009ead0665941cc5f693d9c7d8`. Run `python3 tools/windows_fonts.py check` in the committed checkout on WSL with the pack dependencies, an interactive Windows desktop and 64-bit Windows Python 3.13 or later on PATH. Leave the registry file untouched. The verifier checks the committed inventory twice and requires all four original names Arial, Segoe UI, Courier New and Times New Roman. Windows enumerated 69 of the 80 source names. Coexistence with the other 11 is untested.

The desktop worker loads the verified files for its process only. GDI reads each selected file back, including the collection and individual name table for regional faces. DirectWrite selects from a private collection by family, weight, width and italic or oblique slope and rejects simulations. Each of the 29 complete four-style groups was selected by family and style. Titanium 1.001 returned Regular under all four GDI requests. Filling only the shared PANOSE classification in Regular restored the three other files. Their outlines, layout, hinting and widths remain unchanged.

The Windows EDIT control uses the selected GDI font in a hidden desktop window. It renders Hamburg where available, otherwise a sequence from the face's own mapping. The comparison uses its character positions. The extra Neodymium sample AgTy 123 compares the control with DrawTextW for the complete line. Drawing isolated digits produced different ink in Neodymium JP Bold. No claim is made for isolated digit runs. The check covers applications with private registration. System-wide discovery, automatic substitution, persistent installation and arbitrary document pagination are outside this test.

## Ink and clipping

At 48 pixels per em, 28,523 mapped outline positions extend past Windows line metrics. The GDI probe draws those glyph indices without smoothing against a white background in a 256 pixel square at baseline 128. For each affected face a temporary private comparison copy has a distinct name and two em of space above and below the baseline. The probe checks every table except name, head and OS/2 for byte equality and compares the padded raster with the actual one. Any lost ink inside the line fails. [Clipped characters](clipped.json) lists all 21,574 observed losses after the Germanium 1.103 update by file, zero-based face index and Unicode or symbol code. The list covers 225 faces and 1,717 distinct codes. Results depend on size and rasterizer. Combining marks tested by themselves can behave differently in shaped text.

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
| germanium | 8 | 8 | 1866 |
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

Use the same command with one of these controls. Each must exit 1 with its own diagnostic and an unchanged Windows inventory. Run the clean command again to verify recovery. A Windows guard serializes runs and compares independent snapshots of the user and machine font inventories and registry values. Machine files are identified by their file IDs, sizes, timestamps and attributes. The supervisor locks each copy for reading. It records the parent directory identity, unique prefix and copy identities and hashes in a prefixed owned.json and deletes only its own files after the desktop job exits. The guard recovers a failed supervisor from that record. It also checks earlier per-directory receipts and removes matching copies only after verifying the original directory, file identities and pack hashes. Before removing an empty legacy directory it moves the receipt beside it. A retry can then finish removing the directory or the receipt after an interruption at either step. Directories without a matching receipt are left alone. A replaced file or incomplete record is preserved and reported. No persistent installation or registry repair is required.

On 21 December 2026 each row ran as a separate failure and clean retry pair, in order. Each failure exited 1 with the diagnostic below. Every row restored the Windows inventory on both runs, left no staging entries and returned 0 on the immediate clean retry with 300 outlines, 10 bitmap strikes, 80 targets, 69 original names and 21,600 GDI clips. The competing registration is private to the supervisor and verified again after the desktop child exits. The early guard exit and four staging controls stop before the competing registration or desktop worker starts.

The staging process writes unpublished files with NTFS delete-on-close handles. It syncs and links the complete receipt first, then links the fonts before closing their temporary handles. Each run uses a unique filename prefix directly under the existing user temporary folder. No per-run directory is created. The guard verifies the parent identity and the absence of every prefixed entry after cleanup. An independent process checks both outer guard exits. This requires a local NTFS temporary folder. No registry import or permanent installation is involved.

| Control | Observed failure | Inventory | Staging files | Competitor | Clean retry |
| --- | --- | --- | --- | --- | --- |
| `--control early` | Guard exit 50 before receipt | Equal | Removed | Before start | Passed |
| `--control late` | Guard exit 51 after cleanup | Equal | Removed | Preserved | Passed |
| `--control copy` | Exit 47 during copy | Equal | Removed | Before start | Passed |
| `--control journal` | Exit 48 before receipt link | Equal | Removed | Before start | Passed |
| `--control link` | Exit 49 after first font link | Equal | Removed | Before start | Passed |
| `--control crash` | Exit 44 after two registrations | Equal | Removed | Preserved | Passed |
| `--control hang` | Timeout after outline signal | Equal | Removed | Preserved | Passed |
| `--control stall` | Exit 45 in cleanup | Equal | Removed | Preserved | Passed |
| `--control sharing` | Error 32 on removal | Equal | Removed | Preserved | Passed |
| `--control supervisor` | Exit 46 after staging | Equal | Removed | Before start | Passed |
| `--control competitor` | Independent copy retained | Equal | Removed | Preserved | Passed |
| `--control missing` | Arial substituted for Titanium | Equal | Removed | Preserved | Passed |

The hang control registers the pack and signals a Windows event after the first GDI outline and native EDIT comparison. A timeout before that signal fails the control. The probes use private copies of open fonts only. Installed family inventories and registry snapshots stay on the host.

## Germanium 1.103

At 48 pixels the first build added GDI losses on Ṳ in Medium Italic and Ḫ in SemiBold Italic. The new script coverage changed hint selection for the Latin marks below capitals. Setting those marks to the Latin default in the hinting recipe removed both losses. The final run lost no additional positions compared with v2.020 and recovered 20 positions in Medium and six in SemiBold. The line metrics and old mapped outlines are unchanged. All 1,866 remaining Germanium losses are in the earlier reviewed inventory. This result covers the Windows probe at its specified size.
