# The installed font manifest

`tools/pack.py build` writes `system/manifest.json` as UTF-8 JSON. Schema 1 permits additional fields. Changing the meaning of an existing field requires a new schema number.

Use the file registry name when registering a whole file. For the Impossible OS face catalogue, map each face registry name to the enclosing file and the face index. Each set of names is unique without regard to case. For example, `Argon Bold (TrueType)` selects index 0 in `Argon-Bold.ttf`. Face values use OpenType for CFF and TrueType for TrueType outlines. For a TTC file, Windows joined full names in face order with ` & `, appended ` (TrueType)` even for CFF and kept the first 259 UTF-16 code units. The Bold and Regular collection values therefore end mid-name. Always use the full face records for display and lookup. The Bismuth bitmap library uses its family name, all cell sizes in resource order and the OEM 437 suffix. Individual OS face values use the family, one cell size and the Raster suffix.

Metrics use horizontal header units for outline fonts. Divide by units per em and multiply by the requested size. The line advance is ascent minus signed descent plus line gap. Bitmap metrics use pixels at the native cell height, with FNT external leading as the gap and the cell height as the nominal em. Only bitmap faces include cell and charset. Only outline faces include SFNT names, width, italic, embedding and character count.

| Field | Meaning |
| --- | --- |
| `schema` | Integer contract version |
| `destination` | Installation folder in the OS image |
| `defaults` | Family names by job |
| `defaults.ui` | Interface |
| `defaults.mono` | Fixed pitch |
| `defaults.emoji` | Emoji |
| `defaults.icons` | Interface icons |
| `defaults.math` | Mathematical typesetting |
| `defaults.console` | Console |
| `defaults.cjk` | Locale-specific defaults |
| `defaults.cjk.ja` | Japanese |
| `defaults.cjk.ko` | Korean |
| `defaults.cjk.zh-Hans` | Simplified Chinese |
| `defaults.cjk.zh-Hant-TW` | Traditional Chinese for Taiwan |
| `defaults.cjk.zh-Hant-HK` | Traditional Chinese for Hong Kong |
| `families` | Catalogue records ordered by slug |
| `families[].slug` | Stable family identifier |
| `families[].name` | Display name |
| `families[].role` | Intended use |
| `families[].replaces` | Human-readable alternatives |
| `families[].version` | Release string |
| `families[].licence` | Licence identifier or description |
| `families[].protected` | Boolean, true prevents removal of a system family |
| `fonts` | Installed files ordered by filename |
| `fonts[].file` | Filename relative to destination |
| `fonts[].slug` | Owning catalogue identifier |
| `fonts[].bytes` | File length in bytes |
| `fonts[].sha256` | Lowercase hexadecimal digest of installed bytes |
| `fonts[].registry_name` | Value name for the entire file |
| `fonts[].faces` | Faces in source or resource order |
| `fonts[].faces[].index` | Zero-based position within this file |
| `fonts[].faces[].registry_name` | OS value name for this face |
| `fonts[].faces[].family` | Typographic family, falling back to legacy or bitmap family |
| `fonts[].faces[].style` | Typographic style or legacy subfamily, Regular for bitmap |
| `fonts[].faces[].full_name` | SFNT name ID 4 |
| `fonts[].faces[].gdi_family` | SFNT name ID 1 |
| `fonts[].faces[].postscript_name` | SFNT name ID 6 |
| `fonts[].faces[].weight` | Weight class or FNT weight |
| `fonts[].faces[].width` | OS/2 width class |
| `fonts[].faces[].italic` | Boolean from OS/2 fsSelection bit 0 |
| `fonts[].faces[].characters` | Number of mappings in the best Unicode cmap |
| `fonts[].faces[].embedding` | OS/2 fsType flags, zero required |
| `fonts[].faces[].ascent` | hhea ascent or pixels above baseline |
| `fonts[].faces[].descent` | hhea descent or bitmap ascent minus cell height |
| `fonts[].faces[].line_gap` | hhea lineGap or bitmap external leading |
| `fonts[].faces[].units_per_em` | head unitsPerEm or bitmap cell height |
| `fonts[].faces[].cell` | Pixel width and height in that order |
| `fonts[].faces[].charset` | FNT character set number |
| `substitutes` | Family substitutions |
| `substitutes.*` | Each key names a requested family and its value names the replacement |
