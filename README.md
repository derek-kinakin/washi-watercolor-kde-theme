# Washi Watercolor — KDE Plasma 6 Desktop Theme (Prototype 3)

A complete custom desktop theme suite for **KDE Plasma 6.8** combining:
- **Japanese Watercolor Palette**: Warm washi paper surfaces, Mt. Fuji cerulean active blues, muted rosewood/dusty vermilion inactive reds, and deep indigo-sumi ink — with **zero pure white (`#FFFFFF`)** and **zero neutral greys (`R=G=B`)** in all visible theme artwork.
- **Windows Whistler-Inspired Window Decoration** (`KWin/Decoration` QML): Two-zone light-left → dark-right active blue / inactive rosewood titlebars, **3 selectable titlebar transition motifs** (default **Whistler Watercolor Scatter**, **Sakura Branch B1 — True Sakura & Umber**, and **Sakura Branch B2 — Tonal Watercolor**, selectable under *Window Decorations → Configure*), full colored beveled borders, flattened titlebar-blended `_`, `□`/`⧉`, `×` buttons, and soft indigo drop shadows.
- **Qt Plastique-Inspired Application Style** (`Kvantum 1.1.6`): Tactile 3D bevels, gradients, recessed inputs with `5 px` horizontal padding, complete 9-patch `16 px` scrollbars with arrows and embossed 3×3 grip dots, Pale Fuji Sky Wash unfocused/sidebar highlights (`#D7E6F3` → `#BDD6EA`), attached active tabs, and soft popup shadows. *(Known upstream quirk: QML `SpinBox` controls in System Settings always compute `leftPadding=0` under Kvantum; regular Qt widgets and ComboBoxes are padded normally.)*
- **Plasma Desktop Style** (`Plasma/Theme`): Warm washi panels (solid & adaptive translucent), popups/dialogs, tooltips, desktop widget cards, plasmoid headers/footers, task manager buttons across all 4 panel edges (Mt. Fuji cerulean active bar / Muted Rosewood open-window bar), Plastique Plasma buttons, Pale Fuji Sky Wash view items, tabs, frames, lineedits, meters, and circular sliders.
- **Global Theme (`Plasma/LookAndFeel`), Login Splash Screen & Wallpaper**: One-click `Washi Watercolor` entry in **System Settings → Global Theme**, custom Mt. Fuji & sakura watercolor wallpaper (`1344×756` + Lanczos-upscaled `3840×2160`), warm washi splash screen, preview thumbnails, and bundled `Open Sans` / `Source Code Pro` typography defaults.
- **GTK 3 & GTK 4 / Libadwaita CSS Sync**: Matching warm washi surfaces, Plastique button bevels, `5 px` input padding, `16 px` scrollbars, Pale Fuji Sky Wash unfocused selections, and muted rosewood backdrop headerbars.

---

## Palette & Typography

| Role | Color | Hex |
| :--- | :--- | :--- |
| View / Document Surface | Sunlit Washi Ivory | `#FAF6EC` |
| Alternate View Surface | Soft Washi | `#F2ECE0` |
| Window / Panel Surface | Warm Parchment | `#EFE9DE` |
| Recessed / Header Surface | Aged Washi | `#E5DDD0` / `#E8E0D2` |
| Button Gradient | Highlight → Mid → Bottom | `#F7F2E8` → `#EDE5D7` → `#DFD5C5` |
| Primary Text / Ink | Deep Indigo-Sumi | `#2B3245` |
| Secondary / Disabled Ink | Plum-Slate / Plum-Sand | `#5D5564` / `#8E848C` |
| Active Titlebar & Accent | Fuji Cerulean ↔ Sky Blend | `#4B77AD` ↔ `#7BA5CE` |
| Unfocused Selection Wash | Pale Fuji Sky Wash | `#D7E6F3` → `#BDD6EA` |
| Inactive Titlebar | Muted Rosewood ↔ Blend | `#B86662` ↔ `#CE8A84` |
| Link / Visited / Positive / Neutral / Negative | Watercolor Accents | `#33669E` / `#7E557B` / `#467E68` / `#C4783A` / `#B23839` |

**Bundled Font Preset:**
- General / Menu: `Open Sans 10.5pt`
- Fixed width: `Source Code Pro 10pt`
- Toolbar: `Open Sans 10pt`
- Small: `Open Sans 9pt`
- Window title: `Open Sans Semibold 10.5pt`

**Standard Icon Theme Pairing:**
- `Gruvbox-Plus-Light` with **`gold`** folder color from [SylEleuth/gruvbox-plus-icon-pack](https://github.com/SylEleuth/gruvbox-plus-icon-pack) (set in Global Theme `defaults` and applied by `install.sh --apply` when installed).

---

## Structure

```text
kde-theme-watercolor/
├── palette.json                                   # Single source of truth for palette values
├── color-scheme/
│   └── WashiWatercolor.colors                     # KDE Plasma 6 Color Scheme (+ [WM] colors)
├── window-decoration/
│   └── kwin_decoration_washi_watercolor/          # KWin/Decoration QML package (Whistler style)
│       ├── metadata.json
│       └── contents/
│           ├── config/main.xml
│           └── ui/{config.ui,main.qml,WhistlerButton.qml}
├── kvantum/
│   └── WashiWatercolor/                           # Generated Kvantum 1.1.6 widget theme
│       ├── WashiWatercolor.kvconfig
│       └── WashiWatercolor.svg
├── plasma-desktoptheme/
│   └── WashiWatercolor/                           # Generated Plasma 6.8 Desktop Style (23 SVGs)
│       ├── metadata.json
│       ├── plasmarc
│       ├── colors
│       ├── dialogs/
│       ├── opaque/
│       ├── solid/
│       ├── translucent/
│       └── widgets/
├── wallpaper/
│   └── WashiWatercolor/                           # Custom Japanese watercolor wallpaper package
│       ├── metadata.json
│       └── contents/{screenshot.png,images/{1344x756,3840x2160}.png}
├── look-and-feel/
│   └── org.washiwatercolor.desktop/               # Global Theme bundle + Splash + Previews
│       ├── metadata.json
│       └── contents/
│           ├── defaults
│           ├── previews/{preview.png,fullscreenpreview.jpg}
│           └── splash/{Splash.qml,images/washi-emblem.svg}
├── gtk/
│   ├── gtk-3.0/washi-watercolor.css               # GTK 3 overrides
│   └── gtk-4.0/washi-watercolor.css               # GTK 4 / Libadwaita overrides
└── scripts/
    ├── build_kvantum.py                           # Deterministic Kvantum theme generator
    ├── build_plasma_theme.py                      # Deterministic Plasma Desktop Style generator
    └── install.sh                                 # User-space installer, applier & uninstaller
```

---

## Usage

### Regenerate generated assets
```bash
python3 scripts/build_kvantum.py
python3 scripts/build_plasma_theme.py
```

### Install all 7 layers (no changes to active desktop)
```bash
./scripts/install.sh
```
Installs to:
- `~/.local/share/color-schemes/WashiWatercolor.colors`
- `~/.local/share/kwin/decorations/kwin_decoration_washi_watercolor/`
- `~/.config/Kvantum/WashiWatercolor/`
- `~/.local/share/plasma/desktoptheme/WashiWatercolor/`
- `~/.local/share/wallpapers/WashiWatercolor/`
- `~/.local/share/plasma/look-and-feel/org.washiwatercolor.desktop/`
- `~/.config/gtk-3.0/washi-watercolor.css` & `~/.config/gtk-4.0/washi-watercolor.css` (safely imported via `@import` line in `gtk.css`)

### Install and apply immediately
```bash
./scripts/install.sh --apply
```
Once installed, **Washi Watercolor** also appears as a single entry under **System Settings → Colors & Themes → Global Theme**.

### Setup on another machine
1. Install KDE Plasma 6 (Aurorae), Kvantum for Qt 6, and (optionally) **Open Sans** / **Source Code Pro** fonts.
2. Install **Gruvbox-Plus-Light** from [SylEleuth/gruvbox-plus-icon-pack](https://github.com/SylEleuth/gruvbox-plus-icon-pack) and switch its folder color to `gold`:
   ```bash
   ./folders-color-chooser -c gold
   ```
3. Clone this repository and run `./scripts/install.sh --apply`.

### Preview widgets in Kvantum Preview
```bash
./scripts/install.sh --preview
```

### Uninstall / Revert
```bash
./scripts/install.sh --uninstall
```
Safely removes all Washi Watercolor files, clears cached Plasma SVGs, and strips only the `washi-watercolor` `@import` line from `gtk.css` (preserving any other custom GTK CSS). Switch back to **Breeze** in **System Settings → Colors & Themes**.
