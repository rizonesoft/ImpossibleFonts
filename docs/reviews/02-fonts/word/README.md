# Desktop Word proof

Run from WSL on the licensed, signed-in Windows desktop with Word, Python 3.13 or later and pywin32 (tested with Python 3.14 and pywin32 312). Provision the Windows module with `python.exe -m pip install pywin32==312` if needed. Run `uv run --no-project --with-requirements tools/requirements.txt python tests/word_documents.py`. Leave the six replacement faces uninstalled and keep other Word windows stable during the run.

The two checked [documents](../../../../tests/documents/) contain original face names. The test generates explicit replacement copies and controls, comparing the complete packages with the reviewed SHA-256 list before opening them. Regenerate with `word_documents.package` and review both originals and the outputs of `word_documents.cases` before updating those pins for any recipe or font change. Never commit a reference export. Only the open fonts appear in the pictures here.

## Symbols

[Word slots](slots.png) run from hexadecimal 20 to FF in rows of 16. The first cell is a space. Gaps outside the source maps are intentional. The shared counts are 188 for Symbol, 223 for Wingdings, 217 for Wingdings 2, 208 for Wingdings 3 and 223 for Webdings. Sulfur adds the Euro at A0. Word drew every mapped slot through explicit symbol and private-use text runs, plus the printable ASCII range through ordinary text. This includes a and p. The test compares the exported contours with the reviewed open pack, checks visible ink, verifies agreement between encodings and checks original face selection separately. Word gives the embedded fonts temporary names. The open versions and drawings identify them in the export.

The pictures preserve the intended differences described in the family notes, including the framed window at Wingdings FF, Noto substitutes and the heavier ballot boxes. The original and replacement symbol samples wrapped identically across all 13 widths. The [assembled pieces](pieces.png) show a continuous radical bar, horizontal arrow, square bracket, braces with middle pieces and integrals at both heights. The gap on the standalone vertical arrows remains as documented. The test detects an extra break in the bracket.

## Equations

[Word equations](math.png) show the fraction centred across its rule, the degree beside the radical, the radical bar above the fraction, the integral with limits above and below and the two aligned matrix rows inside tall parentheses. All five typed accents widen and stay centred. All six reaction arrows extend across the long label with joined bars. The opposing harpoons are closer together than the other pairs. The Cambria Math reference exercises the same editable constructs. Both faces kept the equations inside their pages. The letter widths differ. In the 110 to 170 point mixed-text sweep at five point intervals, only the 115 point example put the trailing word on different lines.

Word exported blank equations when Manganese Math was only embedded. With a non-enumerable font, ordinary text used Manganese but equations fell back to Cambria Math. The probe therefore registers only the checked Manganese Math file temporarily in the Windows session before starting Word. Other applications can see that face during the test. There is no registry installation, font broadcast or substitution change. The five symbol fonts are embedded in private copies only. This tests explicit face selection in desktop Word. It does not test automatic substitution or Excel.

## Recovery

The controller uses an exclusive Windows mutex and a kill-on-close job for each worker tree. Only a Word window in the launched process supplies the automation object. The test refuses existing replacement families and checks the font inventory after each run. Controls exercise an interrupted journal write, termination after registration, failed removal and a hung Word worker. A stale registration record under the local profile's Temp/ImpossibleWord-* directory is checked before the next probe. If identity or inventory cannot be reconciled, keep the record and inspect the reported Windows state before retrying. Never remove another application's registration.

Seven rendered controls must fail at their intended comparisons. These swap two slots, change the version under the same name, substitute Arial, widen a symbol, break a bracket join, clip the fraction and shorten the circumflex. Startup or input failures cannot count as these rejections.
