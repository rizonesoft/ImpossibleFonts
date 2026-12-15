# The font system: one pack, managed the way Windows does it

Status: direction given by the owner on 2026-12-15 ("it should ultimately be the same and work the same as the Fonts folder management in Windows"). The behaviour below is Windows 11's unless it says otherwise.

## What is being built?

Impossible OS ships 35 font families from this repository, finds them through one catalog, and lets a person see, install, hide and remove fonts exactly where a Windows user looks for that. There is no separate font manager program: the work belongs to the parts of the system that own it.

## Who owns what?

| Part | Windows | Impossible OS | Owner |
| --- | --- | --- | --- |
| The fonts and their facts | Shipped files | `system/` and its `manifest.json` | Impossible Fonts |
| Where they live | `C:\Windows\Fonts` | `C:\Impossible\Fonts` | OS image build |
| What is installed | `CurrentVersion\Fonts` in `HKLM`, and `HKCU` for one user | The same keys | OS font catalog |
| What replaces a missing font | `CurrentVersion\FontSubstitutes` | The same key, from the pack | OS font catalog |
| Finding and loading | GDI, DirectWrite | One catalog under both | `08-graphics-ui/TODO-02` |
| The Fonts folder | Explorer's view of the folder | File Manager's view of the folder | `09-desktop-shell/TODO-09` |
| Looking at one file | `fontview.exe` | A small viewer opened by double-click | `11-apps/TODO-13` |
| The modern page | Settings, Personalization, Fonts | The same page | `09-desktop-shell/TODO-11` |

## How does a font reach the screen?

1. The OS imports `system/` at a pinned commit and the image build copies the fonts to `C:\Impossible\Fonts`.
2. On first boot the catalog fills the registry from `manifest.json`: one value per face, the substitutes, and the default for each job.
3. At every boot the catalog reads names and metrics only. A font file is opened when text first needs it, and its memory can be given back. The pack is 166 MB, and the loader of today reads a whole file into memory, so loading everything is not an option.
4. A program asks for a name. The order is: an installed family, then a substitute, then the default for that job. `Segoe UI` gives Selenium UI and `Arial` gives Argon, and a real Arial wins if the user installs one under that name. Windows applies a substitute even then; an OS that never ships the originals should not hide a font its user chose to install.
5. A character the font lacks goes through the fallback list: the interface font, then the script's font (Neodymium for Chinese, Japanese and Korean, in the order of the user's language), then Neon for emoji, then the symbol fonts, then a visible missing-character box.

## What can a person do, and where?

| Action | Where | What happens |
| --- | --- | --- |
| Browse | Fonts folder | One tile per family with a live sample; open it to see its styles |
| Preview | Double-click a font file | The viewer: names, licence, sizes, Install |
| Install for me | Viewer, or right-click, Install | Copies to the user's font folder, writes `HKCU`; no elevation |
| Install for everyone | Right-click, for all users | Elevates, copies to `C:\Impossible\Fonts`, writes `HKLM` |
| Install by dropping | Drag files onto the folder or the Settings page | The same as Install |
| Delete | Fonts folder | Removes file and registry value; a system font is refused with the reason |
| Hide and Show | Fonts folder | Hidden fonts leave the font lists of programs and still draw |
| Find a font | Settings page or folder search | By name, script, style or the font it replaces |
| Change font settings | Link in the folder | Hide by language, restore the default fonts |

Every change sends `WM_FONTCHANGE`, so open programs update without a restart. A font in use is removed when its last user closes it.

## Which fonts may not be removed?

The families the system itself draws with: Selenium UI, Tellurium Mono, Neon, Iodine, Neodymium and Bismuth. **Restore default font settings** brings back every file and registry value of the pack. The bytes come from the other system slot, or from the recovery image when that one is damaged too, and each is checked against the hash in the manifest before it is used.

## Can the collection grow without breaking anything?

Yes, and that is a rule of the design (owner, 2026-12-15), because a pack gains families and a person installs hundreds of fonts.

- **No fixed number.** The catalog has no limit on families, faces or files in its code. Today's loader has eight slots; those remain only as names for the system's own jobs.
- **The image follows its content.** The size of the OS image is worked out from what goes into it plus free space for updates, and a build that does not fit stops with the numbers. It never leaves a font out in silence. `manifest.json` gives the size of every file.
- **Memory follows use.** A font costs a catalog entry until text needs it.
- **A full disk refuses one font.** Installing checks the space first, writes to a temporary name and then renames, so a failure leaves the fonts that were there.
- **An update keeps what people installed.** Their fonts and registry values are still there after the system switches to its other slot, and after a pack adds, renames or retires a family.

## How are untrusted fonts kept from doing harm?

A font is a program in disguise and has been a common way into kernels. A user's font is parsed and drawn outside the kernel. Until that process exists, only fonts of the pack, whose hashes are in the manifest, are read by the kernel. A file that fails a bounds check is refused with a reason and never half loaded.

## What changes when Selenium UI replaces Selawik?

Measured on 2026-12-15 from the two sets of files:

- Every one of Selawik's 348 characters is in Selenium UI, which has 408.
- Regular differs in width for 1 of them, Bold for 3 and **Semibold for 326**. The OS uses Semibold as its bold interface face, so labels change width.
- The line is taller: ascent plus descent is 1.330 em, against 1.200. Baselines and control heights move unless the code stops assuming the old numbers.

Selenium UI is width matched to Segoe UI, which is the OS's own target in `08-graphics-ui/TODO-02` section 1, so the new numbers are the wanted ones. The boot splash and crash screen draw from pictures made of Selawik at build time; those are made again.

Tellurium Mono replaces Cascadia Code, its own base. Iodine does not replace the Fluent icon fonts yet: it answers to Segoe Fluent Icons, by Segoe's code points, while the OS draws from Fluent System Icons, another Microsoft font with its own code points.

## Who draws the icons?

Impossible SDK draws every symbol (its Impossible Symbols, by the owner's decision of 2026-12-09), to the standard in Impossible Brand's `docs/icons.md`. Iodine is how those drawings reach a Windows program that asks for Segoe Fluent Icons or Segoe MDL2 Assets by code point (owner, 2026-12-15). Until the SDK's set is complete, Iodine fills the gaps with Fluent UI System Icons, and each release replaces the ones the SDK has drawn since. Every symbol is judged here one by one before it enters the font, with a recorded verdict for that exact drawing, because the SDK's checks prove a drawing is clean and not that it is good. A refused symbol goes back to the SDK with the reason. A daily check compares Iodine with the SDK as it compares the OS with this pack. Programs built with the SDK and the OS shell use the SDK's drawings directly and never need the font.

## What is Bismuth for?

Bismuth is the bitmap font: ten pixel cells and all 256 characters of code page 437. It gives the terminal a raster option, and its PSF files suit text drawn before the font system exists (boot menu, recovery, crash screen), where nothing may depend on a rasterizer. The name `Terminal` resolves to Tellurium Mono, as the pack says, until Bismuth is proved on a real Windows console (D02 T01 section 4); the pack then changes that one mapping and the OS follows with its next pin.

## How do the two repositories stay in step?

The folder's git tree id is its identity, as it is for every import of the OS.

- **Forward:** `tools/os_sync.py release` checks, tags and announces a pack. The OS moves its pin in one commit.
- **Drift:** the OS refuses a commit whose copy differs from its pin, and a check here compares both main branches daily. A copy without a pin, or a pin that is no full commit id on main, counts as drift. The fix is to pull the pin again.
- **Back:** a change the OS wants is proposed here as a pull request, built from source, released, and then imported.

## What did we decide against?

| Option | Why not |
| --- | --- |
| A separate font manager program | Windows has none; the owner withdrew it on 2026-12-15 |
| Loading every font at boot | 166 MB of memory for fonts that mostly stay unused |
| Shipping the variable fonts as well | They share family names with the static ones, and only one may be installed |
| Showing substitutes in font lists | Windows does not; a document should name the font it really uses |
