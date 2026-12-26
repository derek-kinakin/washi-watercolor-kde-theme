#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

DATA_HOME="${XDG_DATA_HOME:-${HOME}/.local/share}"
CONFIG_HOME="${XDG_CONFIG_HOME:-${HOME}/.config}"
CACHE_DIR="${XDG_CACHE_HOME:-${HOME}/.cache}"

COLOR_SRC="${REPO_ROOT}/color-scheme/WashiWatercolor.colors"
DECO_SRC="${REPO_ROOT}/window-decoration/kwin_decoration_washi_watercolor"
KV_SRC="${REPO_ROOT}/kvantum/WashiWatercolor"
PLASMA_SRC="${REPO_ROOT}/plasma-desktoptheme/WashiWatercolor"
WALLPAPER_SRC="${REPO_ROOT}/wallpaper/WashiWatercolor"
LAF_SRC="${REPO_ROOT}/look-and-feel/org.washiwatercolor.desktop"
GTK3_SRC="${REPO_ROOT}/gtk/gtk-3.0/washi-watercolor.css"
GTK4_SRC="${REPO_ROOT}/gtk/gtk-4.0/washi-watercolor.css"

COLOR_DST="${DATA_HOME}/color-schemes/WashiWatercolor.colors"
DECO_DST="${DATA_HOME}/kwin/decorations/kwin_decoration_washi_watercolor"
KV_DST="${CONFIG_HOME}/Kvantum/WashiWatercolor"
PLASMA_DST="${DATA_HOME}/plasma/desktoptheme/WashiWatercolor"
WALLPAPER_DST="${DATA_HOME}/wallpapers/WashiWatercolor"
LAF_DST="${DATA_HOME}/plasma/look-and-feel/org.washiwatercolor.desktop"
GTK3_DIR="${CONFIG_HOME}/gtk-3.0"
GTK4_DIR="${CONFIG_HOME}/gtk-4.0"
GTK_IMPORT_LINE="@import 'washi-watercolor.css'; /* washi-watercolor */"

usage() {
    cat <<'EOF'
Usage: ./scripts/install.sh [OPTION]

Install Washi Watercolor (Prototype 3) into user directories
(no root required).

Options:
  (no args)    Install all 7 layers: Color Scheme, KWin Decoration, Kvantum,
               Plasma Style, Wallpaper, Global Theme, and GTK 3/4 CSS
  --apply      Install and immediately apply the complete theme, Open Sans fonts,
               splash screen, and watercolor wallpaper to Plasma 6
  --preview    Install and open kvantumpreview for the WashiWatercolor widget style
  --uninstall  Remove installed Washi Watercolor files, SVG cache, and GTK @import lines
  -h, --help   Show this help message
EOF
}

link_gtk_css() {
    local src="$1"
    local dir="$2"
    mkdir -p "${dir}"
    install -m 0644 "${src}" "${dir}/washi-watercolor.css"
    local gtk_css="${dir}/gtk.css"
    if [[ ! -f "${gtk_css}" ]]; then
        printf '%s\n' "${GTK_IMPORT_LINE}" > "${gtk_css}"
    elif ! grep -Fq "washi-watercolor" "${gtk_css}"; then
        printf '\n%s\n' "${GTK_IMPORT_LINE}" >> "${gtk_css}"
    fi
}

unlink_gtk_css() {
    local dir="$1"
    rm -f "${dir}/washi-watercolor.css"
    local gtk_css="${dir}/gtk.css"
    if [[ -f "${gtk_css}" ]]; then
        local tmp_file
        tmp_file="$(mktemp)"
        grep -Fv "washi-watercolor" "${gtk_css}" > "${tmp_file}" || true
        mv "${tmp_file}" "${gtk_css}"
        if [[ ! -s "${gtk_css}" ]]; then
            rm -f "${gtk_css}"
        fi
    fi
}

install_files() {
    if [[ ! -f "${KV_SRC}/WashiWatercolor.svg" || ! -f "${KV_SRC}/WashiWatercolor.kvconfig" ]]; then
        echo "Kvantum assets missing; running scripts/build_kvantum.py..."
        python3 "${REPO_ROOT}/scripts/build_kvantum.py"
    fi

    if [[ ! -f "${PLASMA_SRC}/metadata.json" ]]; then
        echo "Plasma Style assets missing; running scripts/build_plasma_theme.py..."
        python3 "${REPO_ROOT}/scripts/build_plasma_theme.py"
    fi

    echo "Installing Color Scheme -> ${COLOR_DST}"
    mkdir -p "$(dirname "${COLOR_DST}")"
    install -m 0644 "${COLOR_SRC}" "${COLOR_DST}"

    echo "Installing KWin QML Window Decoration -> ${DECO_DST}"
    mkdir -p "$(dirname "${DECO_DST}")"
    rm -rf "${DECO_DST}"
    cp -r "${DECO_SRC}" "${DECO_DST}"

    echo "Installing Kvantum Theme -> ${KV_DST}"
    mkdir -p "$(dirname "${KV_DST}")"
    rm -rf "${KV_DST}"
    cp -r "${KV_SRC}" "${KV_DST}"

    echo "Installing Plasma Desktop Style -> ${PLASMA_DST}"
    mkdir -p "$(dirname "${PLASMA_DST}")"
    rm -rf "${PLASMA_DST}"
    cp -r "${PLASMA_SRC}" "${PLASMA_DST}"

    echo "Installing Wallpaper -> ${WALLPAPER_DST}"
    mkdir -p "$(dirname "${WALLPAPER_DST}")"
    rm -rf "${WALLPAPER_DST}"
    cp -r "${WALLPAPER_SRC}" "${WALLPAPER_DST}"

    echo "Installing Global Theme (Look & Feel + Splash) -> ${LAF_DST}"
    mkdir -p "$(dirname "${LAF_DST}")"
    rm -rf "${LAF_DST}"
    cp -r "${LAF_SRC}" "${LAF_DST}"

    echo "Installing GTK 3 & GTK 4 CSS overrides..."
    link_gtk_css "${GTK3_SRC}" "${GTK3_DIR}"
    link_gtk_css "${GTK4_SRC}" "${GTK4_DIR}"

    echo "Clearing cached Plasma SVGs for WashiWatercolor..."
    rm -f "${CACHE_DIR}"/plasma_theme_WashiWatercolor*.kcache

    echo "Done. Installed Washi Watercolor (Prototype 3)."
}

apply_theme() {
    install_files

    echo "Applying Color Scheme: WashiWatercolor"
    if command -v plasma-apply-colorscheme >/dev/null 2>&1; then
        plasma-apply-colorscheme WashiWatercolor || true
    fi

    echo "Applying Plasma Desktop Style: WashiWatercolor"
    if command -v plasma-apply-desktoptheme >/dev/null 2>&1; then
        plasma-apply-desktoptheme WashiWatercolor || true
    fi

    echo "Applying Kvantum Widget Style: WashiWatercolor"
    if command -v kvantummanager >/dev/null 2>&1; then
        kvantummanager --set WashiWatercolor || true
    fi

    if command -v kwriteconfig6 >/dev/null 2>&1; then
        kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle kvantum

        echo "Applying Open Sans / Source Code Pro font preset..."
        kwriteconfig6 --file kdeglobals --group General --key font "Open Sans,10.5,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
        kwriteconfig6 --file kdeglobals --group General --key fixed "Source Code Pro,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
        kwriteconfig6 --file kdeglobals --group General --key smallestReadableFont "Open Sans,9,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
        kwriteconfig6 --file kdeglobals --group General --key toolBarFont "Open Sans,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
        kwriteconfig6 --file kdeglobals --group General --key menuFont "Open Sans,10.5,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
        kwriteconfig6 --file kdeglobals --group WM --key activeFont "Open Sans,10.5,-1,5,600,0,0,0,0,0,0,0,0,0,0,1,Semibold"

        echo "Applying KWin Window Decoration: kwin_decoration_washi_watercolor"
        kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.kwin.aurorae
        kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme kwin_decoration_washi_watercolor

        echo "Applying Splash Screen: org.washiwatercolor.desktop"
        kwriteconfig6 --file ksplashrc --group KSplash --key Theme org.washiwatercolor.desktop

        if [[ -d "${DATA_HOME}/icons/Gruvbox-Plus-Light" || -d "/usr/share/icons/Gruvbox-Plus-Light" ]]; then
            echo "Applying Icon Theme: Gruvbox-Plus-Light"
            kwriteconfig6 --file kdeglobals --group Icons --key Theme Gruvbox-Plus-Light
        else
            echo "Note: Gruvbox-Plus-Light icon theme is not installed yet; keeping current icon theme."
            echo "      Install from https://github.com/SylEleuth/gruvbox-plus-icon-pack and run './folders-color-chooser -c gold'."
        fi
    fi

    if command -v plasma-apply-wallpaperimage >/dev/null 2>&1 && [[ -f "${WALLPAPER_DST}/contents/images/3840x2160.png" ]]; then
        echo "Applying Wallpaper: WashiWatercolor"
        plasma-apply-wallpaperimage "${WALLPAPER_DST}/contents/images/3840x2160.png" || true
    fi

    if command -v qdbus6 >/dev/null 2>&1 && [[ -n "${DBUS_SESSION_BUS_ADDRESS:-}" ]]; then
        echo "Reloading KWin..."
        qdbus6 org.kde.KWin /KWin reconfigure || true
    else
        echo "Note: Run 'qdbus6 org.kde.KWin /KWin reconfigure' inside your Plasma session (or log out/in) to reload window borders."
    fi

    echo "Applied! Restart open Qt/GTK applications to pick up the updated styles and fonts."
}

preview_theme() {
    install_files
    if command -v kvantummanager >/dev/null 2>&1; then
        kvantummanager --set WashiWatercolor || true
    fi
    if command -v kvantumpreview >/dev/null 2>&1; then
        exec kvantumpreview
    else
        echo "kvantumpreview not found." >&2
        exit 1
    fi
}

uninstall_files() {
    echo "Removing Washi Watercolor files..."
    rm -f "${COLOR_DST}"
    rm -rf "${DECO_DST}"
    rm -rf "${KV_DST}"
    rm -rf "${PLASMA_DST}"
    rm -rf "${WALLPAPER_DST}"
    rm -rf "${LAF_DST}"
    unlink_gtk_css "${GTK3_DIR}"
    unlink_gtk_css "${GTK4_DIR}"
    rm -f "${CACHE_DIR}"/plasma_theme_WashiWatercolor*.kcache
    echo "Uninstalled. Switch back to Breeze in System Settings if currently active."
}

case "${1:-}" in
    "")
        install_files
        ;;
    --apply)
        apply_theme
        ;;
    --preview)
        preview_theme
        ;;
    --uninstall)
        uninstall_files
        ;;
    -h|--help)
        usage
        ;;
    *)
        echo "Unknown option: $1" >&2
        usage >&2
        exit 1
        ;;
esac
