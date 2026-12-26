/*
    Washi Watercolor (Windows Whistler-inspired) caption button.
    Uses only QtQuick and org.kde.kwin.decoration.
    Flattened translucent design that blends cleanly into the titlebar.
*/
import QtQuick
import org.kde.kwin.decoration

DecorationButton {
    id: button

    property real size: 20
    property color titleColor: "#4B77AD"
    property color titleBlendColor: "#7BA5CE"
    property color glyphColor: "#FAF6EC"
    property bool animateButtons: true
    property int animationDuration: 120

    readonly property bool isClose: button.buttonType === DecorationOptions.DecorationButtonClose
    readonly property bool isActive: decoration.client.active
    readonly property bool isMaximized: decoration.client.maximized

    readonly property color washiLight: "#FBF7EE"
    readonly property color washiCream: "#FAF6EC"
    readonly property color shadowInk: "#232B3D"
    readonly property color closeHoverTop: "#C84A4B"
    readonly property color closeHoverBottom: "#A83436"
    readonly property color closePressColor: "#982E30"

    readonly property color outerBorderColor: {
        if (button.isClose && (button.hovered || button.pressed)) {
            return Qt.rgba(button.washiLight.r, button.washiLight.g, button.washiLight.b, 0.75);
        }
        if (button.pressed || button.toggled) {
            return Qt.rgba(button.washiLight.r, button.washiLight.g, button.washiLight.b, 0.50);
        }
        if (button.hovered) {
            return Qt.rgba(button.washiLight.r, button.washiLight.g, button.washiLight.b, 0.78);
        }
        return Qt.rgba(button.washiLight.r, button.washiLight.g, button.washiLight.b, button.isActive ? 0.42 : 0.30);
    }

    readonly property color faceTopColor: {
        if (button.isClose && button.pressed) {
            return Qt.rgba(button.closePressColor.r, button.closePressColor.g, button.closePressColor.b, 0.92);
        }
        if (button.isClose && button.hovered) {
            return Qt.rgba(button.closeHoverTop.r, button.closeHoverTop.g, button.closeHoverTop.b, 0.85);
        }
        if (button.pressed || button.toggled) {
            return Qt.rgba(button.shadowInk.r, button.shadowInk.g, button.shadowInk.b, 0.24);
        }
        if (button.hovered) {
            return Qt.rgba(button.washiLight.r, button.washiLight.g, button.washiLight.b, 0.22);
        }
        return Qt.rgba(button.washiLight.r, button.washiLight.g, button.washiLight.b, 0.08);
    }

    readonly property color faceBottomColor: {
        if (button.isClose && button.pressed) {
            return Qt.rgba(button.closePressColor.r, button.closePressColor.g, button.closePressColor.b, 0.92);
        }
        if (button.isClose && button.hovered) {
            return Qt.rgba(button.closeHoverBottom.r, button.closeHoverBottom.g, button.closeHoverBottom.b, 0.90);
        }
        if (button.pressed || button.toggled) {
            return Qt.rgba(button.shadowInk.r, button.shadowInk.g, button.shadowInk.b, 0.12);
        }
        if (button.hovered) {
            return Qt.rgba(button.washiLight.r, button.washiLight.g, button.washiLight.b, 0.10);
        }
        return Qt.rgba(button.shadowInk.r, button.shadowInk.g, button.shadowInk.b, 0.04);
    }

    readonly property color activeGlyphColor: button.isClose && (button.hovered || button.pressed) ? button.washiCream : button.glyphColor
    readonly property color glyphShadowColor: Qt.rgba(button.shadowInk.r, button.shadowInk.g, button.shadowInk.b, 0.28)

    width: size
    height: size
    opacity: button.enabled ? 1.0 : 0.50

    Behavior on opacity {
        enabled: button.animateButtons && button.animationDuration > 0
        NumberAnimation { duration: button.animationDuration }
    }

    // Flat, titlebar-blended Whistler button frame
    Rectangle {
        id: frame
        anchors.fill: parent
        radius: 2
        border.width: 1
        border.color: button.outerBorderColor

        gradient: Gradient {
            GradientStop {
                position: 0.0
                color: button.faceTopColor
                Behavior on color {
                    enabled: button.animateButtons && button.animationDuration > 0
                    ColorAnimation { duration: button.animationDuration }
                }
            }
            GradientStop {
                position: 1.0
                color: button.faceBottomColor
                Behavior on color {
                    enabled: button.animateButtons && button.animationDuration > 0
                    ColorAnimation { duration: button.animationDuration }
                }
            }
        }

        Behavior on border.color {
            enabled: button.animateButtons && button.animationDuration > 0
            ColorAnimation { duration: button.animationDuration }
        }

        // Delicate recessed inner top hairline when pressed or toggled
        Rectangle {
            visible: button.pressed || button.toggled
            height: 1
            anchors {
                top: parent.top
                left: parent.left
                right: parent.right
                topMargin: 1
                leftMargin: 1
                rightMargin: 1
            }
            color: Qt.rgba(button.shadowInk.r, button.shadowInk.g, button.shadowInk.b, 0.25)
        }

        // Delicate recessed inner left hairline when pressed or toggled
        Rectangle {
            visible: button.pressed || button.toggled
            width: 1
            anchors {
                top: parent.top
                bottom: parent.bottom
                left: parent.left
                topMargin: 1
                bottomMargin: 1
                leftMargin: 1
            }
            color: Qt.rgba(button.shadowInk.r, button.shadowInk.g, button.shadowInk.b, 0.25)
        }
    }

    // Simple, high-contrast vector glyph drawn in pure QML Canvas
    Canvas {
        id: glyphCanvas
        anchors.fill: parent
        antialiasing: true
        renderTarget: Canvas.Image

        function drawGlyph(ctx, strokeColor, offsetX, offsetY, w, h) {
            var cx = w / 2 + offsetX;
            var cy = h / 2 + offsetY;
            var s = Math.max(7, Math.round(Math.min(w, h) * 0.44));
            var half = Math.floor(s / 2);
            var lw = Math.max(1.5, Math.min(2.2, s * 0.21));

            ctx.strokeStyle = strokeColor;
            ctx.fillStyle = strokeColor;
            ctx.lineWidth = lw;
            ctx.lineCap = "square";
            ctx.lineJoin = "miter";

            switch (button.buttonType) {
            case DecorationOptions.DecorationButtonMinimize: {
                var barY = Math.round(cy + half - lw / 2);
                ctx.fillRect(Math.round(cx - half), Math.round(barY - lw * 0.55), s, Math.max(2, Math.round(lw * 1.15)));
                break;
            }
            case DecorationOptions.DecorationButtonMaximizeRestore: {
                if (button.isMaximized) {
                    // Overlapping double mini-windows
                    var bw = Math.max(5, s - 2);
                    var bh = Math.max(4, s - 2);
                    var backX = Math.round(cx - half + 2);
                    var backY = Math.round(cy - half);
                    var frontX = Math.round(cx - half);
                    var frontY = Math.round(cy - half + 2);

                    ctx.lineWidth = 1.25;
                    ctx.beginPath();
                    ctx.moveTo(backX, frontY);
                    ctx.lineTo(backX, backY);
                    ctx.lineTo(backX + bw, backY);
                    ctx.lineTo(backX + bw, backY + bh);
                    ctx.lineTo(frontX + bw, backY + bh);
                    ctx.stroke();
                    ctx.fillRect(backX, backY, bw, 2);

                    ctx.strokeRect(frontX + 0.5, frontY + 0.5, bw - 1, bh - 1);
                    ctx.fillRect(frontX, frontY, bw, 2);
                } else {
                    // Single crisp hollow window square with thick top title bar
                    var x0 = Math.round(cx - half);
                    var y0 = Math.round(cy - half);
                    ctx.lineWidth = Math.max(1.25, lw * 0.72);
                    ctx.strokeRect(x0 + 0.6, y0 + 0.6, s - 1.2, s - 1.2);
                    ctx.fillRect(x0, y0, s, Math.max(2, Math.round(lw * 1.2)));
                }
                break;
            }
            case DecorationOptions.DecorationButtonClose: {
                var r = half - 0.5;
                ctx.lineWidth = Math.max(1.75, lw * 1.02);
                ctx.lineCap = "round";
                ctx.beginPath();
                ctx.moveTo(cx - r, cy - r);
                ctx.lineTo(cx + r, cy + r);
                ctx.moveTo(cx + r, cy - r);
                ctx.lineTo(cx - r, cy + r);
                ctx.stroke();
                break;
            }
            case DecorationOptions.DecorationButtonQuickHelp: {
                ctx.font = "bold " + Math.max(10, Math.round(s * 1.25)) + "px sans-serif";
                ctx.textAlign = "center";
                ctx.textBaseline = "middle";
                ctx.fillText("?", cx, cy + 0.5);
                break;
            }
            case DecorationOptions.DecorationButtonApplicationMenu: {
                var barH = Math.max(1.5, lw * 0.85);
                var xStart = Math.round(cx - half);
                ctx.fillRect(xStart, Math.round(cy - half + 0.5), s, barH);
                ctx.fillRect(xStart, Math.round(cy - barH / 2), s, barH);
                ctx.fillRect(xStart, Math.round(cy + half - barH - 0.5), s, barH);
                break;
            }
            case DecorationOptions.DecorationButtonOnAllDesktops: {
                var pr = Math.max(2.5, half * 0.72);
                ctx.lineWidth = 1.4;
                ctx.beginPath();
                ctx.arc(cx, cy, pr, 0, Math.PI * 2);
                if (button.toggled) {
                    ctx.fill();
                } else {
                    ctx.stroke();
                }
                ctx.beginPath();
                ctx.arc(cx, cy, Math.max(1.2, pr * 0.35), 0, Math.PI * 2);
                ctx.fill();
                break;
            }
            case DecorationOptions.DecorationButtonKeepAbove: {
                var topY = Math.round(cy - half + 1);
                ctx.fillRect(Math.round(cx - half), topY, s, Math.max(1.5, Math.round(lw * 0.8)));
                ctx.lineWidth = Math.max(1.4, lw * 0.82);
                ctx.lineCap = "round";
                ctx.lineJoin = "round";
                ctx.beginPath();
                ctx.moveTo(cx - half + 1, cy + half - 1);
                ctx.lineTo(cx, cy - 0.5);
                ctx.lineTo(cx + half - 1, cy + half - 1);
                ctx.stroke();
                break;
            }
            case DecorationOptions.DecorationButtonKeepBelow: {
                var botY = Math.round(cy + half - Math.max(1.5, Math.round(lw * 0.8)));
                ctx.fillRect(Math.round(cx - half), botY, s, Math.max(1.5, Math.round(lw * 0.8)));
                ctx.lineWidth = Math.max(1.4, lw * 0.82);
                ctx.lineCap = "round";
                ctx.lineJoin = "round";
                ctx.beginPath();
                ctx.moveTo(cx - half + 1, cy - half + 1);
                ctx.lineTo(cx, cy + 0.5);
                ctx.lineTo(cx + half - 1, cy - half + 1);
                ctx.stroke();
                break;
            }
            case DecorationOptions.DecorationButtonShade: {
                var shY = Math.round(cy - half + 1);
                ctx.fillRect(Math.round(cx - half), shY, s, Math.max(1.5, Math.round(lw * 0.8)));
                ctx.lineWidth = Math.max(1.4, lw * 0.82);
                ctx.lineCap = "round";
                ctx.lineJoin = "round";
                ctx.beginPath();
                if (button.toggled) {
                    ctx.moveTo(cx - half + 1, cy + 0.5);
                    ctx.lineTo(cx, cy + half - 1);
                    ctx.lineTo(cx + half - 1, cy + 0.5);
                } else {
                    ctx.moveTo(cx - half + 1, cy + half - 1);
                    ctx.lineTo(cx, cy + 0.5);
                    ctx.lineTo(cx + half - 1, cy + half - 1);
                }
                ctx.stroke();
                break;
            }
            default:
                break;
            }
        }

        onPaint: {
            var ctx = getContext("2d");
            ctx.reset();
            ctx.clearRect(0, 0, width, height);

            var pressShift = (button.pressed || button.toggled) ? 1 : 0;
            if (!button.pressed) {
                drawGlyph(ctx, button.glyphShadowColor, 1, 1, width, height);
            }
            drawGlyph(ctx, button.activeGlyphColor, pressShift, pressShift, width, height);
        }
    }

    onWidthChanged: glyphCanvas.requestPaint()
    onHeightChanged: glyphCanvas.requestPaint()
    onHoveredChanged: glyphCanvas.requestPaint()
    onPressedChanged: glyphCanvas.requestPaint()
    onToggledChanged: glyphCanvas.requestPaint()
    onActiveGlyphColorChanged: glyphCanvas.requestPaint()
    onIsActiveChanged: glyphCanvas.requestPaint()
    onIsMaximizedChanged: glyphCanvas.requestPaint()

    Component.onCompleted: {
        if (button.buttonType === DecorationOptions.DecorationButtonQuickHelp) {
            visible = Qt.binding(function() { return decoration.client.providesContextHelp; });
        } else if (button.buttonType === DecorationOptions.DecorationButtonApplicationMenu) {
            visible = Qt.binding(function() { return decoration.client.hasApplicationMenu; });
        }
        glyphCanvas.requestPaint();
    }
}
