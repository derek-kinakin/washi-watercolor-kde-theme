/*
    Washi Watercolor — KDE Plasma 6 Login Splash Screen.
    Matches Plasma 6.8 stage contract (stage 2 fade-in, stage 5 indicator fade-out).
*/
import QtQuick
import org.kde.kirigami as Kirigami

Rectangle {
    id: root

    property int stage

    gradient: Gradient {
        GradientStop { position: 0.0; color: "#f7f2e8" }
        GradientStop { position: 0.55; color: "#efe9de" }
        GradientStop { position: 1.0; color: "#e5ddd0" }
    }

    onStageChanged: {
        if (stage == 2) {
            introAnimation.running = true;
        } else if (stage == 5) {
            outroAnimation.running = true;
        }
    }

    // Subtle soft watercolor accent washes along top-right and bottom-left
    Rectangle {
        width: parent.width * 0.48
        height: parent.height * 0.45
        radius: width * 0.5
        anchors {
            top: parent.top
            right: parent.right
            topMargin: -height * 0.58
            rightMargin: -width * 0.22
        }
        color: Qt.rgba(0.808, 0.541, 0.518, 0.14)
    }

    Rectangle {
        width: parent.width * 0.52
        height: parent.height * 0.48
        radius: width * 0.5
        anchors {
            bottom: parent.bottom
            left: parent.left
            bottomMargin: -height * 0.56
            leftMargin: -width * 0.20
        }
        color: Qt.rgba(0.482, 0.647, 0.808, 0.16)
    }

    Item {
        id: content
        anchors.fill: parent
        opacity: 0

        Column {
            id: centerBlock
            spacing: Kirigami.Units.largeSpacing * 1.2
            anchors.centerIn: parent

            Image {
                id: emblem
                readonly property real size: Kirigami.Units.gridUnit * 8.5
                width: size
                height: size
                source: "images/washi-emblem.svg"
                sourceSize.width: size
                sourceSize.height: size
                asynchronous: true
                anchors.horizontalCenter: parent.horizontalCenter
            }

            Column {
                spacing: 4
                anchors.horizontalCenter: parent.horizontalCenter

                Text {
                    text: "Washi Watercolor"
                    font.family: "Open Sans"
                    font.weight: Font.DemiBold
                    font.pixelSize: Math.round(Kirigami.Units.gridUnit * 1.45)
                    color: "#2b3245"
                    anchors.horizontalCenter: parent.horizontalCenter
                }

                Text {
                    text: "KDE Plasma 6"
                    font.family: "Open Sans"
                    font.pixelSize: Math.round(Kirigami.Units.gridUnit * 0.85)
                    color: "#5d5564"
                    anchors.horizontalCenter: parent.horizontalCenter
                }
            }
        }

        // Minimal rotating cerulean watercolor arc indicator (pure QML Canvas)
        Item {
            id: busyIndicator
            width: Kirigami.Units.gridUnit * 2.2
            height: width
            anchors {
                top: centerBlock.bottom
                topMargin: Kirigami.Units.gridUnit * 2.4
                horizontalCenter: parent.horizontalCenter
            }

            Canvas {
                id: spinnerCanvas
                anchors.fill: parent
                antialiasing: true
                onPaint: {
                    var ctx = getContext("2d");
                    ctx.reset();
                    var cx = width / 2;
                    var cy = height / 2;
                    var r = Math.min(cx, cy) - 3;

                    ctx.beginPath();
                    ctx.arc(cx, cy, r, 0, Math.PI * 2);
                    ctx.strokeStyle = Qt.rgba(0.773, 0.725, 0.655, 0.55);
                    ctx.lineWidth = 2.5;
                    ctx.stroke();

                    ctx.beginPath();
                    ctx.arc(cx, cy, r, -Math.PI / 2, Math.PI * 0.25);
                    ctx.strokeStyle = "#4b77ad";
                    ctx.lineWidth = 2.8;
                    ctx.lineCap = "round";
                    ctx.stroke();
                }
                Component.onCompleted: requestPaint()
            }

            RotationAnimator on rotation {
                from: 0
                to: 360
                duration: 1800
                loops: Animation.Infinite
                running: Kirigami.Units.longDuration > 1
            }
        }

        // Bottom subtle accent bar echoing Whistler active blue / inactive rosewood
        Row {
            anchors {
                bottom: parent.bottom
                horizontalCenter: parent.horizontalCenter
                bottomMargin: Kirigami.Units.gridUnit * 2
            }
            spacing: 6

            Rectangle { width: 28; height: 3; radius: 1.5; color: "#4b77ad" }
            Rectangle { width: 14; height: 3; radius: 1.5; color: "#7ba5ce" }
            Rectangle { width: 14; height: 3; radius: 1.5; color: "#ce8a84" }
            Rectangle { width: 28; height: 3; radius: 1.5; color: "#b86662" }
        }
    }

    OpacityAnimator {
        id: introAnimation
        running: false
        target: content
        from: 0
        to: 1
        duration: Kirigami.Units.veryLongDuration * 2
        easing.type: Easing.InOutQuad
    }

    OpacityAnimator {
        id: outroAnimation
        running: false
        target: busyIndicator
        from: 1
        to: 0
        duration: Kirigami.Units.longDuration
        easing.type: Easing.InOutQuad
    }
}
