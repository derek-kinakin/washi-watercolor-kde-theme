/*
    Washi Watercolor (Windows Whistler-inspired) KWin QML Window Decoration.
    - Active titlebar: Mt. Fuji cerulean blue (from [WM] activeBackground / activeBlend)
    - Inactive titlebar: Muted rosewood red (from [WM] inactiveBackground / inactiveBlend)
    - Full colored window border with crisp inner/outer bevels
    - Stepped translucent pixel-block motif along the titlebar
    - Soft indigo watercolor drop shadow beneath unmaximized windows
*/
import QtQuick
import org.kde.kwin.decoration

Decoration {
    id: root
    alpha: true

    ColorHelper {
        id: colorHelper
    }

    DecorationOptions {
        id: options
        deco: decoration
    }

    property int borderSize: decorationSettings.borderSize
    property int titleAlignment: Text.AlignLeft
    property bool coloredBorder: true
    property bool showWhistlerBlocks: true
    property string motifMode: "whistler"
    property bool showDropShadow: true
    property bool animateButtons: true
    property int animationDuration: 0

    readonly property bool isSakuraMode: root.motifMode === "sakuraTrue" || root.motifMode === "sakuraTonal"

    // Updated sakura branch layout (20x64 sub-grid: 6 blossoms, thickened branch & root flare, left-side floating petals)
    readonly property var sakuraSplitCols: [22, 22, 25, 25, 28, 28, 30, 30, 32, 32, 34, 34, 36, 36, 38, 38, 39, 39, 40, 40]
    readonly property var sakuraRows: [
        "....ff..............kkKK........................................",
        "....ff..............kkKK........................................",
        "............pp........kkKKbb......bb............................",
        "............pp........bbKKbb......bb............................",
        "......ss............bbccrrKKKKKKrrccrr..........................",
        "......ss............bbccrrKKKKKKrrccrr..........................",
        "pp....................rr....kkKK..bb............................",
        "pp....................rr...kkkKK..bb............................",
        "........ff....bb........kkkkkkkkKK..............................",
        "........ff....bb.......kkkkkk.kkKK..............................",
        "............rrccbbkkkkkkk...bbkkkkKKkk........bb................",
        "............rrccbbkkkkkk....bbkk.kKKkk........bb................",
        "....ss......kkrr..........bbccrr..kkKKkkkkkkrrccbb..............",
        "....ss....kkkkrr..........bbccrr..kkKKkkkkkkrrccbb..............",
        "..........kk........ff....kkrr......kkKKkk....rr................",
        "..........pp........ffbb..kkrr......kkKKkk....rr................",
        "..........pp........frbbrkkk.........kkKKKKK....................",
        "....pp..............bbccbbkk.........kkKKKKK....................",
        "....pp..............krbbr...........kkkkkkkKK...................",
        "................ss..kkbb............kkkkkkkKKkkKKK.............."
    ]
    property var sakuraTiles: []

    function buildSakuraTiles() {
        var tiles = [];
        for (var r = 0; r < root.sakuraRows.length; r++) {
            var line = root.sakuraRows[r];
            var c = 0;
            while (c < line.length) {
                var ch = line.charAt(c);
                if (ch !== "." && ch !== " ") {
                    var start = c;
                    while (c < line.length && line.charAt(c) === ch) {
                        c++;
                    }
                    tiles.push({ row: r, col: start, span: c - start, ch: ch });
                } else {
                    c++;
                }
            }
        }
        return tiles;
    }

    function sakuraTileColor(ch) {
        if (root.motifMode === "sakuraTrue") {
            if (decoration.client.active) {
                switch (ch) {
                case "K": return Qt.rgba(0x44 / 255, 0x2e / 255, 0x2e / 255, 0.94);
                case "k": return Qt.rgba(0x64 / 255, 0x45 / 255, 0x42 / 255, 0.90);
                case "c": return Qt.rgba(0xc9 / 255, 0x6d / 255, 0x80 / 255, 0.96);
                case "r": return Qt.rgba(0xe7 / 255, 0xa3 / 255, 0xb2 / 255, 0.96);
                case "b": return Qt.rgba(0xf5 / 255, 0xcf / 255, 0xd7 / 255, 0.96);
                case "p": return Qt.rgba(0xfa / 255, 0xf0 / 255, 0xee / 255, 0.94);
                case "s": return Qt.rgba(0xf5 / 255, 0xcf / 255, 0xd7 / 255, 0.68);
                case "f": return Qt.rgba(0xf5 / 255, 0xcf / 255, 0xd7 / 255, 0.38);
                }
            } else {
                switch (ch) {
                case "K": return Qt.rgba(0x47 / 255, 0x2b / 255, 0x2d / 255, 0.94);
                case "k": return Qt.rgba(0x62 / 255, 0x3f / 255, 0x40 / 255, 0.90);
                case "c": return Qt.rgba(0xa8 / 255, 0x48 / 255, 0x58 / 255, 0.96);
                case "r": return Qt.rgba(0xf6 / 255, 0xd7 / 255, 0xdc / 255, 0.96);
                case "b": return Qt.rgba(0xfa / 255, 0xf0 / 255, 0xee / 255, 0.98);
                case "p": return Qt.rgba(0xfa / 255, 0xf0 / 255, 0xee / 255, 0.96);
                case "s": return Qt.rgba(0xf6 / 255, 0xd7 / 255, 0xdc / 255, 0.72);
                case "f": return Qt.rgba(0xf6 / 255, 0xd7 / 255, 0xdc / 255, 0.42);
                }
            }
        }
        // B2: Tonal Watercolor Palette (dynamically matches active blue / inactive rosewood)
        var base = root.titleBarColor;
        var barkDark = Qt.darker(base, 1.55);
        var barkMid = Qt.darker(base, 1.25);
        var petalMid = Qt.tint(root.titleBarBlendColor, Qt.rgba(0.984, 0.969, 0.933, 0.45));
        var petalSoft = Qt.tint(root.titleBarBlendColor, Qt.rgba(0.984, 0.969, 0.933, 0.65));
        switch (ch) {
        case "K": return Qt.rgba(barkDark.r, barkDark.g, barkDark.b, 0.94);
        case "k": return Qt.rgba(barkMid.r, barkMid.g, barkMid.b, 0.86);
        case "c": return Qt.rgba(base.r, base.g, base.b, 0.94);
        case "r": return Qt.rgba(petalMid.r, petalMid.g, petalMid.b, 0.94);
        case "b": return Qt.rgba(0xfa / 255, 0xf6 / 255, 0xec / 255, 0.94);
        case "p": return Qt.rgba(0xfa / 255, 0xf6 / 255, 0xec / 255, 0.94);
        case "s": return Qt.rgba(petalSoft.r, petalSoft.g, petalSoft.b, 0.68);
        case "f": return Qt.rgba(petalSoft.r, petalSoft.g, petalSoft.b, 0.38);
        }
        return "transparent";
    }

    property color titleBarColor: options.titleBarColor
    property color titleBarBlendColor: options.titleBarBlendColor

    // Two-zone light-left -> dark-right Whistler watercolor titlebar tones
    readonly property color titleLeftStart: root.titleBarBlendColor
    readonly property color titleLeftEnd: Qt.tint(
        root.titleBarBlendColor,
        Qt.rgba(root.titleBarColor.r, root.titleBarColor.g, root.titleBarColor.b, 0.25)
    )
    readonly property color titleMidTone: root.titleBarColor
    readonly property color titleRightStart: Qt.darker(root.titleBarColor, 1.12)
    readonly property color titleRightEnd: Qt.darker(root.titleBarColor, 1.28)

    readonly property color washiLight: "#FBF7EE"
    readonly property color shadowInk: "#232B3D"
    readonly property color borderBaseColor: root.coloredBorder
        ? root.titleBarColor
        : colorHelper.background(decoration.client.active)
    readonly property bool drawShadow: root.showDropShadow && !decoration.client.maximized
    readonly property int buttonSize: Math.max(18, Math.round(caption.implicitHeight + 4))

    Behavior on titleBarColor {
        enabled: root.animationDuration > 0
        ColorAnimation { duration: root.animationDuration }
    }

    Behavior on titleBarBlendColor {
        enabled: root.animationDuration > 0
        ColorAnimation { duration: root.animationDuration }
    }

    function updatePadding() {
        if (root.showDropShadow && !decoration.client.maximized) {
            padding.left = 10;
            padding.right = 10;
            padding.top = 6;
            padding.bottom = 14;
        } else {
            padding.setAllBorders(0);
        }
    }

    function updateTitleHeights() {
        borders.setTitle(topBar.normalHeight);
        maximizedBorders.setTitle(topBar.maximizedHeight);
    }

    function readBorderSize() {
        switch (borderSize) {
        case DecorationOptions.BorderTiny:
            borders.setBorders(3);
            extendedBorders.setAllBorders(0);
            break;
        case DecorationOptions.BorderLarge:
            borders.setBorders(6);
            extendedBorders.setAllBorders(0);
            break;
        case DecorationOptions.BorderVeryLarge:
            borders.setBorders(10);
            extendedBorders.setAllBorders(0);
            break;
        case DecorationOptions.BorderHuge:
            borders.setBorders(14);
            extendedBorders.setAllBorders(0);
            break;
        case DecorationOptions.BorderVeryHuge:
            borders.setBorders(20);
            extendedBorders.setAllBorders(0);
            break;
        case DecorationOptions.BorderOversized:
            borders.setBorders(28);
            extendedBorders.setAllBorders(0);
            break;
        case DecorationOptions.BorderNoSides:
            borders.setBorders(4);
            borders.setSideBorders(2);
            extendedBorders.setSideBorders(2);
            break;
        case DecorationOptions.BorderNone:
            borders.setBorders(1);
            extendedBorders.setBorders(3);
            break;
        case DecorationOptions.BorderNormal:
        default:
            borders.setBorders(4);
            extendedBorders.setAllBorders(0);
            break;
        }
        maximizedBorders.setAllBorders(0);
        updateTitleHeights();
    }

    function readConfig() {
        var alignLeft = decoration.readConfig("titleAlignLeft", true);
        var alignCenter = decoration.readConfig("titleAlignCenter", false);
        var alignRight = decoration.readConfig("titleAlignRight", false);
        if (alignRight) {
            root.titleAlignment = Text.AlignRight;
        } else if (alignCenter) {
            root.titleAlignment = Text.AlignHCenter;
        } else {
            root.titleAlignment = Text.AlignLeft;
        }
        root.coloredBorder = decoration.readConfig("coloredBorder", true);
        root.showWhistlerBlocks = decoration.readConfig("showWhistlerBlocks", true);
        var useSakuraTrue = decoration.readConfig("motifSakuraTrue", false);
        var useSakuraTonal = decoration.readConfig("motifSakuraTonal", false);
        if (useSakuraTrue) {
            root.motifMode = "sakuraTrue";
        } else if (useSakuraTonal) {
            root.motifMode = "sakuraTonal";
        } else {
            root.motifMode = "whistler";
        }
        root.showDropShadow = decoration.readConfig("showDropShadow", true);
        root.animateButtons = decoration.readConfig("animateButtons", true);
        root.animationDuration = (decoration.animationsSupported && root.animateButtons) ? 120 : 0;
        updatePadding();
        updateTitleHeights();
    }

    // Layered indigo watercolor drop shadow beneath unmaximized windows
    Item {
        id: shadowLayer
        anchors.fill: parent
        visible: root.drawShadow

        Repeater {
            model: [
                { expand: 9, offsetY: 4, alphaActive: 0.04, alphaInactive: 0.025, r: 9 },
                { expand: 7, offsetY: 3, alphaActive: 0.06, alphaInactive: 0.04,  r: 7 },
                { expand: 5, offsetY: 3, alphaActive: 0.08, alphaInactive: 0.055, r: 6 },
                { expand: 3, offsetY: 2, alphaActive: 0.10, alphaInactive: 0.07,  r: 4 },
                { expand: 1, offsetY: 2, alphaActive: 0.14, alphaInactive: 0.09,  r: 3 }
            ]
            delegate: Rectangle {
                x: windowFrame.x - modelData.expand
                y: windowFrame.y - modelData.expand + modelData.offsetY
                width: windowFrame.width + modelData.expand * 2
                height: windowFrame.height + modelData.expand * 2
                radius: modelData.r
                color: Qt.rgba(
                    root.shadowInk.r,
                    root.shadowInk.g,
                    root.shadowInk.b,
                    decoration.client.active ? modelData.alphaActive : modelData.alphaInactive
                )
            }
        }
    }

    // Main window frame inset inside shadow padding
    Rectangle {
        id: windowFrame
        anchors {
            fill: parent
            leftMargin: decoration.client.maximized ? 0 : root.padding.left
            rightMargin: decoration.client.maximized ? 0 : root.padding.right
            topMargin: decoration.client.maximized ? 0 : root.padding.top
            bottomMargin: decoration.client.maximized ? 0 : root.padding.bottom
        }
        color: root.borderBaseColor
        radius: decoration.client.maximized ? 0 : 2
        border.width: decoration.client.maximized ? 0 : 1
        border.color: colorHelper.shade(root.borderBaseColor, ColorHelper.DarkShade, 0.7)

        // Left border bevel highlight
        Rectangle {
            id: borderLeftBevel
            visible: !decoration.client.maximized
            width: 1
            anchors {
                left: parent.left
                top: parent.top
                bottom: parent.bottom
                leftMargin: 1
                topMargin: 1
                bottomMargin: 1
            }
            color: Qt.rgba(root.washiLight.r, root.washiLight.g, root.washiLight.b, 0.45)
        }

        // Top outer border bevel highlight
        Rectangle {
            id: borderTopBevel
            visible: !decoration.client.maximized
            height: 1
            anchors {
                left: parent.left
                right: parent.right
                top: parent.top
                leftMargin: 1
                rightMargin: 1
                topMargin: 1
            }
            color: Qt.rgba(root.washiLight.r, root.washiLight.g, root.washiLight.b, 0.45)
        }

        // Right border bevel shadow
        Rectangle {
            id: borderRightBevel
            visible: !decoration.client.maximized
            width: 1
            anchors {
                right: parent.right
                top: parent.top
                bottom: parent.bottom
                rightMargin: 1
                topMargin: 1
                bottomMargin: 1
            }
            color: Qt.rgba(root.shadowInk.r, root.shadowInk.g, root.shadowInk.b, 0.22)
        }

        // Bottom border bevel shadow
        Rectangle {
            id: borderBottomBevel
            visible: !decoration.client.maximized
            height: 1
            anchors {
                left: parent.left
                right: parent.right
                bottom: parent.bottom
                leftMargin: 1
                rightMargin: 1
                bottomMargin: 1
            }
            color: Qt.rgba(root.shadowInk.r, root.shadowInk.g, root.shadowInk.b, 0.22)
        }

        // Titlebar container
        Rectangle {
            id: topBar
            readonly property real normalHeight: titleRow.normalHeight + 4
            readonly property real maximizedHeight: titleRow.maximizedHeight + 2
            readonly property int mosaicRows: 5
            readonly property int mosaicCols: 10
            readonly property int cellWidth: Math.max(5, Math.round(topBar.height / topBar.mosaicRows))
            readonly property int mosaicWidth: topBar.mosaicCols * topBar.cellWidth
            readonly property real splitX: whistlerBlocks.visible
                ? (whistlerBlocks.x + whistlerBlocks.width * 0.5)
                : (topBar.width * 0.65)
            readonly property int sakuraRowCount: root.sakuraRows.length
            readonly property int sakuraColCount: root.sakuraRows.length > 0 ? root.sakuraRows[0].length : 64
            readonly property real sakuraCellW: Math.max(1.25, topBar.height / topBar.sakuraRowCount)
            readonly property int sakuraWidth: Math.round(topBar.sakuraColCount * topBar.sakuraCellW)
            height: decoration.client.maximized ? maximizedHeight : normalHeight
            anchors {
                left: parent.left
                right: parent.right
                top: parent.top
                leftMargin: decoration.client.maximized ? 0 : 1
                rightMargin: decoration.client.maximized ? 0 : 1
                topMargin: decoration.client.maximized ? 0 : 1
            }
            color: root.titleLeftStart
            clip: true

            // Left titlebar zone (lighter wash; full width beneath stepped sakura right zones)
            Rectangle {
                id: titleLeftZone
                x: 0
                width: sakuraMosaic.visible ? parent.width : Math.max(0, topBar.splitX)
                anchors {
                    top: parent.top
                    bottom: parent.bottom
                }
                gradient: Gradient {
                    orientation: Gradient.Horizontal
                    GradientStop {
                        position: 0.0
                        color: root.titleLeftStart
                    }
                    GradientStop {
                        position: 1.0
                        color: root.titleLeftEnd
                    }
                }
            }

            // Right titlebar zone for Whistler mode or narrow/hidden-motif fallback
            Rectangle {
                id: titleRightZone
                visible: !sakuraMosaic.visible
                x: topBar.splitX
                width: Math.max(0, parent.width - topBar.splitX)
                anchors {
                    top: parent.top
                    bottom: parent.bottom
                }
                gradient: Gradient {
                    orientation: Gradient.Horizontal
                    GradientStop {
                        position: 0.0
                        color: root.titleRightStart
                    }
                    GradientStop {
                        position: 1.0
                        color: root.titleRightEnd
                    }
                }
            }

            // Stepped branch-as-divider right titlebar zones for Sakura B1/B2 (zero horizontal banding)
            Item {
                id: sakuraRightZones
                anchors.fill: parent
                visible: sakuraMosaic.visible

                Repeater {
                    model: root.sakuraSplitCols
                    delegate: Item {
                        readonly property int rowTop: Math.round(index * sakuraRightZones.height / topBar.sakuraRowCount)
                        readonly property int rowBot: Math.round((index + 1) * sakuraRightZones.height / topBar.sakuraRowCount)
                        x: sakuraMosaic.x + Math.round(modelData * topBar.sakuraCellW)
                        y: rowTop
                        width: Math.max(0, topBar.width - x)
                        height: Math.max(1, rowBot - rowTop)
                        clip: true

                        Rectangle {
                            x: sakuraMosaic.x - parent.x
                            y: 0
                            width: Math.max(1, topBar.width - sakuraMosaic.x)
                            height: parent.height
                            gradient: Gradient {
                                orientation: Gradient.Horizontal
                                GradientStop {
                                    position: 0.0
                                    color: root.titleRightStart
                                }
                                GradientStop {
                                    position: 1.0
                                    color: root.titleRightEnd
                                }
                            }
                        }
                    }
                }
            }

            // Updated sakura pixel-art branch (20x64 sub-grid, 6 blossoms, left-side petals)
            Item {
                id: sakuraMosaic
                visible: root.showWhistlerBlocks && root.isSakuraMode && topBar.width > 240
                width: topBar.sakuraWidth
                anchors {
                    top: parent.top
                    bottom: parent.bottom
                    right: parent.right
                    rightMargin: Math.max(rightButtonGroup.width + 16, Math.round(topBar.width * 0.14))
                }

                Repeater {
                    model: root.sakuraTiles
                    delegate: Rectangle {
                        readonly property int cellX: Math.round(modelData.col * topBar.sakuraCellW)
                        readonly property int cellXNext: Math.round((modelData.col + modelData.span) * topBar.sakuraCellW)
                        readonly property int cellY: Math.round(modelData.row * sakuraMosaic.height / topBar.sakuraRowCount)
                        readonly property int cellYNext: Math.round((modelData.row + 1) * sakuraMosaic.height / topBar.sakuraRowCount)
                        x: cellX
                        y: cellY
                        width: Math.max(1, cellXNext - cellX)
                        height: Math.max(1, cellYNext - cellY)
                        color: root.sakuraTileColor(modelData.ch)
                    }
                }
            }

            // Full-height Windows Whistler watercolor pixel-grid divider across the seam
            Item {
                id: whistlerBlocks
                visible: root.showWhistlerBlocks && !root.isSakuraMode && topBar.width > 200
                width: topBar.mosaicWidth
                anchors {
                    top: parent.top
                    bottom: parent.bottom
                    right: parent.right
                    rightMargin: Math.max(rightButtonGroup.width + 20, Math.round(topBar.width * 0.16))
                }

                Repeater {
                    model: [
                        // Row 0 (top edge, spans col 0..9 across col 4|5 seam)
                        { row: 0, col: 1, kind: "highlight", a: 0.18 },
                        { row: 0, col: 3, kind: "mid",       a: 0.85 },
                        { row: 0, col: 4, kind: "dark",      a: 0.92 },
                        { row: 0, col: 5, kind: "light",     a: 0.86 },
                        { row: 0, col: 6, kind: "mid",       a: 0.82 },
                        { row: 0, col: 8, kind: "deep",      a: 0.55 },
                        // Row 1
                        { row: 1, col: 0, kind: "mid",       a: 0.35 },
                        { row: 1, col: 2, kind: "mid",       a: 0.68 },
                        { row: 1, col: 3, kind: "dark",      a: 0.72 },
                        { row: 1, col: 4, kind: "dark",      a: 0.95 },
                        { row: 1, col: 5, kind: "mid",       a: 0.78 },
                        { row: 1, col: 6, kind: "light",     a: 0.84 },
                        { row: 1, col: 7, kind: "light",     a: 0.45 },
                        // Row 2 (center row)
                        { row: 2, col: 1, kind: "mid",       a: 0.45 },
                        { row: 2, col: 2, kind: "highlight", a: 0.22 },
                        { row: 2, col: 3, kind: "dark",      a: 0.88 },
                        { row: 2, col: 4, kind: "mid",       a: 0.90 },
                        { row: 2, col: 5, kind: "light",     a: 0.94 },
                        { row: 2, col: 7, kind: "mid",       a: 0.62 },
                        { row: 2, col: 9, kind: "light",     a: 0.28 },
                        // Row 3
                        { row: 3, col: 0, kind: "highlight", a: 0.16 },
                        { row: 3, col: 2, kind: "dark",      a: 0.52 },
                        { row: 3, col: 4, kind: "dark",      a: 0.94 },
                        { row: 3, col: 5, kind: "light",     a: 0.76 },
                        { row: 3, col: 6, kind: "mid",       a: 0.86 },
                        { row: 3, col: 8, kind: "light",     a: 0.36 },
                        // Row 4 (bottom edge, spans col 0..9 across col 4|5 seam)
                        { row: 4, col: 1, kind: "mid",       a: 0.30 },
                        { row: 4, col: 3, kind: "mid",       a: 0.78 },
                        { row: 4, col: 4, kind: "dark",      a: 0.90 },
                        { row: 4, col: 5, kind: "light",     a: 0.88 },
                        { row: 4, col: 6, kind: "deep",      a: 0.48 },
                        { row: 4, col: 7, kind: "light",     a: 0.42 },
                        { row: 4, col: 9, kind: "deep",      a: 0.40 }
                    ]
                    delegate: Rectangle {
                        readonly property int rowTop: Math.round(modelData.row * whistlerBlocks.height / topBar.mosaicRows)
                        readonly property int rowBottom: Math.round((modelData.row + 1) * whistlerBlocks.height / topBar.mosaicRows)
                        x: modelData.col * topBar.cellWidth
                        y: rowTop
                        width: topBar.cellWidth
                        height: Math.max(1, rowBottom - rowTop)
                        color: {
                            if (modelData.kind === "dark") {
                                return Qt.rgba(root.titleRightStart.r, root.titleRightStart.g, root.titleRightStart.b, modelData.a);
                            }
                            if (modelData.kind === "deep") {
                                return Qt.rgba(root.titleRightEnd.r, root.titleRightEnd.g, root.titleRightEnd.b, modelData.a);
                            }
                            if (modelData.kind === "light") {
                                return Qt.rgba(root.titleLeftEnd.r, root.titleLeftEnd.g, root.titleLeftEnd.b, modelData.a);
                            }
                            if (modelData.kind === "highlight") {
                                return Qt.rgba(root.washiLight.r, root.washiLight.g, root.washiLight.b, modelData.a);
                            }
                            return Qt.rgba(root.titleMidTone.r, root.titleMidTone.g, root.titleMidTone.b, modelData.a);
                        }
                    }
                }
            }

            // Very subtle vertical watercolor sheen overlay
            Rectangle {
                anchors.fill: parent
                gradient: Gradient {
                    GradientStop {
                        position: 0.0
                        color: Qt.rgba(root.washiLight.r, root.washiLight.g, root.washiLight.b, 0.12)
                    }
                    GradientStop {
                        position: 0.50
                        color: Qt.rgba(root.shadowInk.r, root.shadowInk.g, root.shadowInk.b, 0.0)
                    }
                    GradientStop {
                        position: 1.0
                        color: Qt.rgba(root.shadowInk.r, root.shadowInk.g, root.shadowInk.b, 0.08)
                    }
                }
            }

            // Top specular hairline along titlebar
            Rectangle {
                height: 1
                anchors {
                    top: parent.top
                    left: parent.left
                    right: parent.right
                }
                color: Qt.rgba(root.washiLight.r, root.washiLight.g, root.washiLight.b, decoration.client.maximized ? 0.24 : 0.35)
            }

            // Bottom 1 px dark hairline separating titlebar from content area
            Rectangle {
                height: 1
                anchors {
                    bottom: parent.bottom
                    left: parent.left
                    right: parent.right
                }
                color: colorHelper.shade(root.titleBarColor, ColorHelper.DarkShade, 0.75)
            }

            // Title text and caption button row
            Item {
                id: titleRow
                readonly property real captionHeight: Math.max(root.buttonSize, caption.implicitHeight + 4)
                readonly property int topMargin: decoration.client.maximized ? 1 : 2
                readonly property int bottomMargin: decoration.client.maximized ? 1 : 2
                readonly property real normalHeight: captionHeight + 4
                readonly property real maximizedHeight: captionHeight + 2

                anchors {
                    fill: parent
                    topMargin: titleRow.topMargin
                    bottomMargin: titleRow.bottomMargin
                    leftMargin: decoration.client.maximized ? 5 : 6
                    rightMargin: decoration.client.maximized ? 4 : 5
                }

                ButtonGroup {
                    id: leftButtonGroup
                    spacing: 3
                    explicitSpacer: root.buttonSize
                    menuButton: menuButtonComponent
                    appMenuButton: appMenuButtonComponent
                    minimizeButton: minimizeButtonComponent
                    maximizeButton: maximizeButtonComponent
                    keepBelowButton: keepBelowButtonComponent
                    keepAboveButton: keepAboveButtonComponent
                    helpButton: helpButtonComponent
                    shadeButton: shadeButtonComponent
                    allDesktopsButton: stickyButtonComponent
                    closeButton: closeButtonComponent
                    buttons: options.titleButtonsLeft
                    anchors {
                        left: parent.left
                        verticalCenter: parent.verticalCenter
                    }
                    height: root.buttonSize
                }

                // Subtle drop shadow under title text for readability on blue & rosewood
                Text {
                    id: captionShadow
                    text: decoration.client.caption
                    textFormat: Text.PlainText
                    font: options.titleFont
                    horizontalAlignment: root.titleAlignment
                    verticalAlignment: Text.AlignVCenter
                    elide: Text.ElideMiddle
                    renderType: Text.NativeRendering
                    color: Qt.rgba(root.shadowInk.r, root.shadowInk.g, root.shadowInk.b, 0.38)
                    anchors {
                        fill: caption
                        leftMargin: 1
                        topMargin: 1
                        rightMargin: -1
                        bottomMargin: -1
                    }
                }

                Text {
                    id: caption
                    text: decoration.client.caption
                    textFormat: Text.PlainText
                    font: options.titleFont
                    horizontalAlignment: root.titleAlignment
                    verticalAlignment: Text.AlignVCenter
                    elide: Text.ElideMiddle
                    renderType: Text.NativeRendering
                    color: options.fontColor

                    Behavior on color {
                        enabled: root.animationDuration > 0
                        ColorAnimation { duration: root.animationDuration }
                    }

                    anchors {
                        left: leftButtonGroup.right
                        right: rightButtonGroup.left
                        verticalCenter: parent.verticalCenter
                        leftMargin: 6
                        rightMargin: 8
                    }
                }

                ButtonGroup {
                    id: rightButtonGroup
                    spacing: 3
                    explicitSpacer: root.buttonSize
                    menuButton: menuButtonComponent
                    appMenuButton: appMenuButtonComponent
                    minimizeButton: minimizeButtonComponent
                    maximizeButton: maximizeButtonComponent
                    keepBelowButton: keepBelowButtonComponent
                    keepAboveButton: keepAboveButtonComponent
                    helpButton: helpButtonComponent
                    shadeButton: shadeButtonComponent
                    allDesktopsButton: stickyButtonComponent
                    closeButton: closeButtonComponent
                    buttons: options.titleButtonsRight
                    anchors {
                        right: parent.right
                        verticalCenter: parent.verticalCenter
                    }
                    height: root.buttonSize
                }

                Component.onCompleted: {
                    decoration.installTitleItem(titleRow);
                }
            }
        }

        // Crisp inner separator line framing the client content area (classic Whistler double-frame)
        Rectangle {
            id: innerFrameSeparator
            visible: !decoration.client.maximized
            color: "transparent"
            border.width: 1
            border.color: colorHelper.shade(root.borderBaseColor, ColorHelper.DarkShade, 0.55)
            anchors {
                fill: parent
                leftMargin: Math.max(1, root.borders.left - 1)
                rightMargin: Math.max(1, root.borders.right - 1)
                topMargin: Math.max(1, root.borders.top - 1)
                bottomMargin: Math.max(1, root.borders.bottom - 1)
            }
        }
    }

    Component {
        id: minimizeButtonComponent
        WhistlerButton {
            buttonType: DecorationOptions.DecorationButtonMinimize
            size: root.buttonSize
            titleColor: root.titleBarColor
            titleBlendColor: root.titleBarBlendColor
            glyphColor: options.fontColor
            animateButtons: root.animateButtons
            animationDuration: root.animationDuration
        }
    }

    Component {
        id: maximizeButtonComponent
        WhistlerButton {
            objectName: "maximizeButton"
            buttonType: DecorationOptions.DecorationButtonMaximizeRestore
            size: root.buttonSize
            titleColor: root.titleBarColor
            titleBlendColor: root.titleBarBlendColor
            glyphColor: options.fontColor
            animateButtons: root.animateButtons
            animationDuration: root.animationDuration
        }
    }

    Component {
        id: closeButtonComponent
        WhistlerButton {
            buttonType: DecorationOptions.DecorationButtonClose
            size: root.buttonSize
            titleColor: root.titleBarColor
            titleBlendColor: root.titleBarBlendColor
            glyphColor: options.fontColor
            animateButtons: root.animateButtons
            animationDuration: root.animationDuration
        }
    }

    Component {
        id: helpButtonComponent
        WhistlerButton {
            buttonType: DecorationOptions.DecorationButtonQuickHelp
            size: root.buttonSize
            titleColor: root.titleBarColor
            titleBlendColor: root.titleBarBlendColor
            glyphColor: options.fontColor
            animateButtons: root.animateButtons
            animationDuration: root.animationDuration
        }
    }

    Component {
        id: appMenuButtonComponent
        WhistlerButton {
            buttonType: DecorationOptions.DecorationButtonApplicationMenu
            size: root.buttonSize
            titleColor: root.titleBarColor
            titleBlendColor: root.titleBarBlendColor
            glyphColor: options.fontColor
            animateButtons: root.animateButtons
            animationDuration: root.animationDuration
        }
    }

    Component {
        id: stickyButtonComponent
        WhistlerButton {
            buttonType: DecorationOptions.DecorationButtonOnAllDesktops
            size: root.buttonSize
            titleColor: root.titleBarColor
            titleBlendColor: root.titleBarBlendColor
            glyphColor: options.fontColor
            animateButtons: root.animateButtons
            animationDuration: root.animationDuration
        }
    }

    Component {
        id: keepAboveButtonComponent
        WhistlerButton {
            buttonType: DecorationOptions.DecorationButtonKeepAbove
            size: root.buttonSize
            titleColor: root.titleBarColor
            titleBlendColor: root.titleBarBlendColor
            glyphColor: options.fontColor
            animateButtons: root.animateButtons
            animationDuration: root.animationDuration
        }
    }

    Component {
        id: keepBelowButtonComponent
        WhistlerButton {
            buttonType: DecorationOptions.DecorationButtonKeepBelow
            size: root.buttonSize
            titleColor: root.titleBarColor
            titleBlendColor: root.titleBarBlendColor
            glyphColor: options.fontColor
            animateButtons: root.animateButtons
            animationDuration: root.animationDuration
        }
    }

    Component {
        id: shadeButtonComponent
        WhistlerButton {
            buttonType: DecorationOptions.DecorationButtonShade
            size: root.buttonSize
            titleColor: root.titleBarColor
            titleBlendColor: root.titleBarBlendColor
            glyphColor: options.fontColor
            animateButtons: root.animateButtons
            animationDuration: root.animationDuration
        }
    }

    Component {
        id: menuButtonComponent
        MenuButton {
            width: root.buttonSize
            height: root.buttonSize
        }
    }

    Connections {
        target: topBar
        function onNormalHeightChanged() {
            root.updateTitleHeights();
        }
        function onMaximizedHeightChanged() {
            root.updateTitleHeights();
        }
    }

    Connections {
        target: decoration.client
        function onMaximizedChanged() {
            root.updatePadding();
            root.updateTitleHeights();
        }
    }

    Connections {
        target: decoration
        function onConfigChanged() {
            root.readConfig();
        }
    }

    Connections {
        target: decorationSettings
        function onBorderSizeChanged() {
            root.readBorderSize();
        }
    }

    Component.onCompleted: {
        root.sakuraTiles = root.buildSakuraTiles();
        readBorderSize();
        readConfig();
        updatePadding();
        updateTitleHeights();
    }
}
