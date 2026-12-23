<!-- guide: sources="families/bismuth/source/make_docs.py" digest=537ed6b8 reviewed=2026-12-23 -->
# Bismuth: byte to Unicode table (IBM code page 437, graphic form)

The FON and PSF files use the 256 slots below. The BDF, PCF and OTB files use Unicode and include additional characters from the open bases. The TTF and WOFF2 files omit the null control.

| | _0 | _1 | _2 | _3 | _4 | _5 | _6 | _7 | _8 | _9 | _A | _B | _C | _D | _E | _F |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **0_** |  | ☺ | ☻ | ♥ | ♦ | ♣ | ♠ | • | ◘ | ○ | ◙ | ♂ | ♀ | ♪ | ♫ | ☼ |
| **1_** | ► | ◄ | ↕ | ‼ | ¶ | § | ▬ | ↨ | ↑ | ↓ | → | ← | ∟ | ↔ | ▲ | ▼ |
| **2_** |  | ! | " | \# | $ | % | & | ' | ( | ) | \* | + | , | - | . | / |
| **3_** | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | : | ; | &lt; | = | &gt; | ? |
| **4_** | @ | A | B | C | D | E | F | G | H | I | J | K | L | M | N | O |
| **5_** | P | Q | R | S | T | U | V | W | X | Y | Z | \[ | \\ | \] | ^ | \_ |
| **6_** | &#96; | a | b | c | d | e | f | g | h | i | j | k | l | m | n | o |
| **7_** | p | q | r | s | t | u | v | w | x | y | z | { | \| | } | ~ | ⌂ |
| **8_** | Ç | ü | é | â | ä | à | å | ç | ê | ë | è | ï | î | ì | Ä | Å |
| **9_** | É | æ | Æ | ô | ö | ò | û | ù | ÿ | Ö | Ü | ¢ | £ | ¥ | ₧ | ƒ |
| **A_** | á | í | ó | ú | ñ | Ñ | ª | º | ¿ | ⌐ | ¬ | ½ | ¼ | ¡ | « | » |
| **B_** | ░ | ▒ | ▓ | │ | ┤ | ╡ | ╢ | ╖ | ╕ | ╣ | ║ | ╗ | ╝ | ╜ | ╛ | ┐ |
| **C_** | └ | ┴ | ┬ | ├ | ─ | ┼ | ╞ | ╟ | ╚ | ╔ | ╩ | ╦ | ╠ | ═ | ╬ | ╧ |
| **D_** | ╨ | ╤ | ╥ | ╙ | ╘ | ╒ | ╓ | ╫ | ╪ | ┘ | ┌ | █ | ▄ | ▌ | ▐ | ▀ |
| **E_** | α | ß | Γ | π | Σ | σ | µ | τ | Φ | Θ | Ω | δ | ∞ | φ | ε | ∩ |
| **F_** | ≡ | ± | ≥ | ≤ | ⌠ | ⌡ | ÷ | ≈ | ° | ∙ | · | √ | ⁿ | ² | ■ |  |

0x00 is blank, 0x20 is the space and 0xFF is the no-break space (U+00A0). The full list with names is in `bismuth-cp437-mapping.csv`.
