import QtQuick
import QtQuick.Controls.Basic as Basic

Basic.Button {
    id: control

    required property color surface
    required property color accent
    required property color limestone
    property bool filled: false
    property bool realmChoice: false
    property bool selected: false
    property real unit: 1

    activeFocusOnTab: true
    font.pixelSize: Math.round(11 * unit)
    font.weight: filled ? Font.DemiBold : Font.Normal
    leftPadding: Math.round(10 * unit)
    rightPadding: leftPadding
    opacity: enabled ? 1 : 0.55
    Accessible.checkable: realmChoice
    Accessible.checked: selected

    contentItem: Text {
        text: control.text
        font: control.font
        color: control.filled ? control.surface : control.limestone
        textFormat: Text.PlainText
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
    }
    background: Rectangle {
        radius: Math.round(3 * control.unit)
        color: control.filled ? control.accent
               : control.hovered || control.down ? Qt.lighter(control.surface, 1.35)
               : control.surface
        border.color: control.activeFocus ? control.limestone : control.accent
        border.width: control.activeFocus ? Math.max(2, Math.round(2 * control.unit)) : 1
    }
    Keys.onReturnPressed: if (enabled) clicked()
    Keys.onEnterPressed: if (enabled) clicked()
}
