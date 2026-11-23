# From the Impossible OS roadmap: todo/11-apps/TODO-13-calendar-utilities.md

These sections as they were on 2026-11-23, when their work moved here (Impossible OS commit 973b8844a). They are a reference: this repository's design and work list win where they differ, names of OS functions in them do not apply here, and an item that is the OS's own work stayed there too.

## 6. Font Manager (OS/2 + Unicode Coverage)

> Base font manager UI (list, 4-size preview, install/remove, `ttf_mgr_reload()`) is specified
> in `§10` -- implement that first.
> This section adds **OS/2 table parsing** for Unicode coverage and detailed font metadata.

**Source file:** `src/apps/fontmgr/fontmgr_os2.c` (extension of `fontmgr.c`)

- [ ] **OS/2 table read** from TTF file:
  - [ ] TTF files are opened via `vfs_open(path)` → `vfs_read` into buffer; scan `sfntVersion` + table directory for tag `"OS/2"` at `buf + offset`
  - [ ] OS/2 table fields to extract: `fsType` (embedding license bits), `fsSelection` (bold/italic/regular flags), `ulUnicodeRange1–4` (128 bits of Unicode block coverage), `sTypoAscender`, `sTypoDescender`, `usWeightClass` (100=Thin…900=Black), `usWidthClass`
  - [ ] `name` table: scan name records for `nameID=1` (Family), `nameID=4` (Full Name), `nameID=0` (Copyright), `nameID=13` (License)
- [ ] **Font details panel** (right side of `fontmgr.exe` window, shows when a font is selected):
  - [ ] Rows: Full Name, Family, Weight Class (`{n} ({name})`), Style (Regular/Bold/Italic from `fsSelection`), Copyright, License description
  - [ ] **Unicode coverage**: iterate `ulUnicodeRange1–4` bits; for each set bit display the corresponding Unicode block name (e.g., bit 0 = "Basic Latin", bit 1 = "Latin-1 Supplement", bit 2 = "Latin Extended-A"…); show as a wrapped tag list (gray rounded pills)
  - [ ] **Embedding flags** from `fsType`: show `"Installable Embedding"` / `"Preview & Print"` / `"Editable Embedding"` / `"No embedding"` label in orange if restricted
- [ ] **`.ttf` double-click** integration: `fontmgr.exe {path}` → open app with that font pre-selected + details panel shown + large 48 pt "Aa Bb Cc 0123" preview + `[Install]` button prominent at top
- [ ] **Set default body font** (from TODO-02 §8): button `[Set as Default Body Font]` → writes to `HKCU\Software\Impossible\Fonts\BodyFont` → calls `ttf_mgr_reload()` → toast `"Restart apps to apply new font"`

## 10. Font Manager App

> **Spawned-by:** root

> **Moved here 2026-11-14 from `09-desktop-shell/TODO-02-file-associations-resources.md` §8** (operator decision: `11-apps` owns the apps; the source section is now a pointer).

`src/apps/fontmgr/fontmgr.c`: list `.ttf` from `C:\Impossible\Fonts\` via VFS. Preview at 12/16/24/36 px with "The quick brown fox…". Install button: copy file + `ttf_mgr_reload()`. Remove button (block system fonts Selawik/Cascadia). Set Default: write `HKCU\Software\Impossible\Theme\Font`.

**Files:** `src/apps/fontmgr/fontmgr.c` (new), `include/apps/fontmgr.h` (new)

> [!NOTE]
> Launch as a desktop window app (not kernel-mode -- but still runs in kernel mode for now, like `gallery.c`). Window: 640×480 px. Left panel: `CTRL_LISTVIEW` of `.ttf` files in `C:\Impossible\Fonts\`; on selection-change: update right preview panel. Right panel: fixed preview strings at 4 sizes using `ttf_get(FONT_UI, px)` where the font slot is temporarily overridden with the selected TTF. **Install**: `dialog_file_open("*.ttf", "C:\\", src_path, MAX_PATH)` → `vfs_copy(src, "C:\\Impossible\\Fonts\\basename")` → `ttf_mgr_reload()` (re-scans `C:\Impossible\Fonts\` and rebuilds the font slot table) → `notify_send("Font installed", basename, ICON_INFO, 3000)`. **Remove guard**: check if font is Selawik or Cascadia (system fonts); if yes: `notify_send("Cannot remove", "System font", ICON_WARNING, 3000)`. **Set Default**: `RegSetValueEx(HKCU, "Software\\Impossible\\Theme\\Font", font_path)` + `wm_post_message_all(WM_THEME_CHANGED, ...)` (TODO-01 §7).

- [ ] `void fontmgr_open(void)` -- create 640×480 px window; scan `C:\Impossible\Fonts\`; populate `CTRL_LISTVIEW`
- [ ] `void fontmgr_draw_preview(gfx_surface_t *s, const char *ttf_path, int32_t x, int32_t y, int32_t w, int32_t h)` -- render preview string at 4 sizes using `ttf_get()` with the font loaded temporarily
- [ ] `int ttf_mgr_reload(void)` -- re-scan `C:\Impossible\Fonts\`; rebuild font cache; return 0 or -1 (add to `font_mgr.h`)
- [ ] Install button callback: `dialog_file_open()` → `vfs_copy()` → `ttf_mgr_reload()` → `notify_send()`; refresh list
- [ ] Remove button callback: guard system fonts ("Selawik", "Cascadia"); `vfs_delete(font_path)`; `ttf_mgr_reload()`; refresh list
- [ ] "Set Default" button: `RegSetValueEx(HKCU, "...\\Theme\\Font", REG_SZ, ttf_path)`; `wm_post_message_all(WM_THEME_CHANGED, 0, 0)`
- [ ] `.ttf` file association (`09-desktop-shell/TODO-02-file-associations-resources.md` §1/`09-desktop-shell/TODO-02-file-associations-resources.md` §2) → launches `fontmgr.exe` with the TTF path as arg → preview the passed font
- [ ] Commit: `"fontmgr: font manager app -- list/preview/install/remove TTF, set default, ttf_mgr_reload()"`

