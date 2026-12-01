import QtQuick
import QtQuick.Controls as Controls
import QtQuick.Controls.Basic as Basic

Item {
    id: root
    width: 1024
    height: 576

    readonly property var realms: [
        { name: "Celestial", key: "celestial", surface: "#162A39", accent: "#EAC978", zenith: "#24394D", seam: "#8F8973" },
        { name: "Terrestrial", key: "terrestrial", surface: "#142821", accent: "#7BC4A5", zenith: "#253B3D", seam: "#777F76" },
        { name: "Xibalba", key: "xibalba", surface: "#231E30", accent: "#DF8F64", zenith: "#111926", seam: "#282837" }
    ]
    property int realmIndex: {
        const requested = config.stringValue("Realm").trim().toLowerCase()
        return Math.max(0, realms.findIndex(realm => realm.key === requested))
    }
    readonly property var realm: realms[realmIndex]
    readonly property color surface: realm.surface
    readonly property color accent: realm.accent
    readonly property color limestone: "#E5DDC9"
    readonly property real unit: Math.max(0.82, Math.min(2.2, width / 1024, height / 576))
    readonly property int margin: Math.max(12, Math.round(Math.min(44 * unit, width * 0.055)))
    readonly property bool stacked: width < 535
    property date clock: new Date()
    property bool signingIn: false
    property string notice: ""
    property string powerAction: ""

    function px(value) { return Math.round(value * unit) }

    function reveal(control) {
        Qt.callLater(() => {
            if (!control.activeFocus || body.contentHeight <= body.height)
                return
            const top = control.mapToItem(body.contentItem, 0, 0).y
            const bottom = top + control.height
            if (top < body.contentY + px(6))
                body.contentY = Math.max(0, top - px(6))
            else if (bottom > body.contentY + body.height - px(6))
                body.contentY = Math.min(body.contentHeight - body.height, bottom - body.height + px(6))
        })
    }

    function signIn() {
        if (signingIn || session.currentIndex < 0)
            return
        if (!account.text.trim()) {
            notice = qsTr("Enter your account.")
            account.forceActiveFocus()
            return
        }
        signingIn = true
        notice = qsTr("Signing in…")
        sddm.login(account.text.trim(), password.text, session.currentIndex)
    }

    Timer {
        interval: 1000
        running: true
        repeat: true
        onTriggered: root.clock = new Date()
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            root.signingIn = false
            root.notice = qsTr("Sign-in failed. Try again.")
            password.clear()
            password.forceActiveFocus()
        }
        function onLoginSucceeded() {
            root.signingIn = false
            password.clear()
            root.notice = qsTr("Sign-in accepted.")
        }
    }

    Rectangle {
        width: root.width
        height: Math.max(root.height - panorama.height + 1, 0)
        gradient: Gradient {
            GradientStop { position: 0; color: root.realm.zenith }
            GradientStop { position: 1; color: root.realm.seam }
        }
    }

    Item {
        id: panorama
        objectName: "panorama"
        anchors.bottom: parent.bottom
        width: parent.width
        height: width / 3

        Repeater {
            model: root.realms
            Image {
                required property int index
                required property var modelData
                anchors.fill: parent
                visible: index === root.realmIndex
                source: "artwork/" + modelData.key + "/composite.png"
                fillMode: Image.PreserveAspectFit
                mipmap: true
            }
        }
        Rectangle {
            width: parent.width
            height: Math.min(parent.height * 0.16, root.px(61))
            gradient: Gradient {
                GradientStop { position: 0; color: root.realm.seam }
                GradientStop { position: 1; color: Qt.alpha(root.realm.seam, 0) }
            }
        }
    }

    Rectangle {
        anchors.bottom: parent.bottom
        width: parent.width
        height: Math.min(panorama.height * 0.38, root.px(115))
        gradient: Gradient {
            GradientStop { position: 0; color: Qt.alpha(root.realm.zenith, 0) }
            GradientStop { position: 1; color: Qt.alpha(root.realm.zenith, 0.93) }
        }
    }

    Flickable {
        id: body
        objectName: "body"
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.bottom: footer.top
        anchors.bottomMargin: root.px(9)
        contentWidth: width
        contentHeight: Math.max(height, panel.y + panel.height + root.px(8), identity.y + identity.height)
        flickableDirection: Flickable.VerticalFlick
        interactive: contentHeight > height
        boundsBehavior: Flickable.StopAtBounds
        clip: true

        Column {
            id: identity
            objectName: "identity"
            x: root.margin
            y: root.stacked ? root.px(25) : root.px(51)
            width: root.stacked ? body.width - 2 * root.margin : panel.x - x - root.px(12)
            spacing: root.px(root.stacked ? 6 : 9)

            Text {
                width: parent.width
                text: sddm.hostName.toUpperCase()
                textFormat: Text.PlainText
                elide: Text.ElideRight
                color: root.limestone
                font.pixelSize: root.px(16)
                font.weight: Font.DemiBold
            }
            Rectangle {
                width: root.px(32)
                height: Math.max(1, root.px(2))
                color: root.accent
            }
            Text {
                text: Qt.formatTime(root.clock, "HH:mm")
                color: root.limestone
                font.family: "Noto Serif"
                font.pixelSize: root.px(root.stacked ? 39 : 53)
            }
            Text {
                width: parent.width
                text: Qt.formatDate(root.clock, qsTr("dddd, d MMMM"))
                textFormat: Text.PlainText
                elide: Text.ElideRight
                color: root.limestone
                font.pixelSize: root.px(13)
            }
        }

        Rectangle {
            id: panel
            objectName: "panel"
            x: body.width - root.margin - width
            y: root.stacked ? identity.y + identity.height + root.px(17) : root.px(76)
            width: root.stacked ? Math.min(body.width - 2 * root.margin, root.px(410)) : root.px(282)
            height: form.height + 2 * root.px(20)
            radius: root.px(5)
            color: root.surface
            border.color: root.accent
            border.width: 1

            Rectangle {
                z: -1
                x: root.px(3)
                y: root.px(3)
                width: parent.width
                height: parent.height
                radius: parent.radius
                color: Qt.alpha(root.realm.zenith, 0.82)
            }
            Rectangle {
                x: root.px(20)
                width: root.px(49)
                height: Math.max(1, root.px(2))
                color: root.accent
            }

            Column {
                id: form
                anchors.top: parent.top
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.margins: root.px(20)
                spacing: root.px(7)

                Text {
                    width: parent.width
                    text: qsTr("Sign in")
                    color: root.limestone
                    font.family: "Noto Serif"
                    font.pixelSize: root.px(27)
                }
                Text {
                    text: qsTr("Account")
                    color: root.limestone
                    font.pixelSize: root.px(11)
                    font.weight: Font.DemiBold
                }
                RealmField {
                    id: account
                    objectName: "account"
                    width: parent.width
                    height: root.px(30)
                    unit: root.unit
                    surface: root.surface
                    accent: root.accent
                    limestone: root.limestone
                    text: userModel.lastUser
                    Accessible.name: qsTr("Account")
                    inputMethodHints: Qt.ImhNoAutoUppercase | Qt.ImhNoPredictiveText
                    onAccepted: password.forceActiveFocus()
                    onActiveFocusChanged: root.reveal(this)
                }
                Text {
                    text: qsTr("Password")
                    color: root.limestone
                    font.pixelSize: root.px(11)
                    font.weight: Font.DemiBold
                }
                RealmField {
                    id: password
                    objectName: "password"
                    width: parent.width
                    height: root.px(36)
                    unit: root.unit
                    surface: root.surface
                    accent: root.accent
                    limestone: root.limestone
                    Accessible.name: qsTr("Password")
                    echoMode: TextInput.Password
                    inputMethodHints: Qt.ImhHiddenText | Qt.ImhSensitiveData | Qt.ImhNoPredictiveText
                    onAccepted: root.signIn()
                    onActiveFocusChanged: root.reveal(this)
                }
                RealmButton {
                    id: submit
                    objectName: "submit"
                    width: parent.width
                    height: root.px(31)
                    unit: root.unit
                    surface: root.surface
                    accent: root.accent
                    limestone: root.limestone
                    text: qsTr("Sign in")
                    filled: true
                    enabled: !root.signingIn && session.currentIndex >= 0
                    onClicked: root.signIn()
                    onActiveFocusChanged: root.reveal(this)
                }
                Row {
                    width: parent.width
                    spacing: root.px(5)

                    Text {
                        id: sessionLabel
                        anchors.verticalCenter: parent.verticalCenter
                        text: qsTr("Session")
                        color: root.limestone
                        font.pixelSize: root.px(10)
                    }
                    Basic.ComboBox {
                        id: session
                        objectName: "session"
                        width: parent.width - sessionLabel.width - parent.spacing
                        height: root.px(29)
                        model: sessionModel
                        textRole: "name"
                        currentIndex: count ? Math.max(0, Math.min(count - 1, sessionModel.lastIndex)) : -1
                        Accessible.name: qsTr("Session")
                        activeFocusOnTab: true
                        font.pixelSize: root.px(11)
                        leftPadding: root.px(8)
                        rightPadding: root.px(22)
                        onActiveFocusChanged: root.reveal(this)

                        contentItem: Text {
                            text: session.count ? session.displayText : qsTr("No sessions")
                            textFormat: Text.PlainText
                            font: session.font
                            color: root.limestone
                            verticalAlignment: Text.AlignVCenter
                            elide: Text.ElideRight
                        }
                        indicator: Text {
                            x: session.width - width - root.px(9)
                            anchors.verticalCenter: parent.verticalCenter
                            text: session.popup.visible ? "▴" : "▾"
                            color: root.accent
                            font.pixelSize: root.px(12)
                        }
                        background: Rectangle {
                            radius: root.px(2)
                            color: Qt.lighter(root.surface, 1.35)
                            border.color: root.limestone
                            border.width: session.activeFocus ? Math.max(2, root.px(2)) : 0
                        }
                        delegate: Basic.ItemDelegate {
                            required property int index
                            required property string name
                            width: session.width
                            height: root.px(30)
                            highlighted: session.highlightedIndex === index
                            contentItem: Text {
                                text: name
                                textFormat: Text.PlainText
                                color: root.limestone
                                font: session.font
                                verticalAlignment: Text.AlignVCenter
                                elide: Text.ElideRight
                            }
                            background: Rectangle {
                                color: parent.highlighted ? Qt.lighter(root.surface, 1.55) : root.surface
                            }
                        }
                        popup.objectName: "sessionPopup"
                        popup.background: Rectangle {
                            color: root.surface
                            border.color: root.accent
                            radius: root.px(2)
                        }
                    }
                }
                Text {
                    visible: text.length > 0
                    width: parent.width
                    text: root.notice
                    textFormat: Text.PlainText
                    wrapMode: Text.WordWrap
                    color: root.limestone
                    font.pixelSize: root.px(11)
                    Accessible.role: Accessible.StaticText
                }
            }
        }
    }

    Item {
        id: footer
        objectName: "footer"
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.margins: root.margin
        height: root.px(31)

        Row {
            id: selector
            anchors.left: parent.left
            spacing: root.px(5)

            Repeater {
                id: realmButtons
                model: root.realms
                RealmButton {
                    required property int index
                    required property var modelData
                    objectName: modelData.key
                    height: footer.height
                    unit: root.unit
                    surface: root.surface
                    accent: root.accent
                    limestone: root.limestone
                    text: modelData.name
                    realmChoice: true
                    selected: index === root.realmIndex
                    filled: selected
                    onClicked: root.realmIndex = index
                    Keys.onLeftPressed: selectNeighbor(-1)
                    Keys.onRightPressed: selectNeighbor(1)

                    function selectNeighbor(delta) {
                        const next = (index + delta + realmButtons.count) % realmButtons.count
                        root.realmIndex = next
                        realmButtons.itemAt(next).forceActiveFocus()
                    }
                }
            }
        }
        RealmButton {
            id: power
            objectName: "power"
            anchors.right: parent.right
            height: footer.height
            unit: root.unit
            surface: root.surface
            accent: root.accent
            limestone: root.limestone
            text: qsTr("Power")
            onClicked: powerMenu.open()

            Basic.Menu {
                id: powerMenu
                objectName: "powerMenu"
                y: -height - root.px(5)
                x: parent.width - width
                width: root.px(150)
                modal: true
                padding: root.px(4)
                Controls.Action {
                    text: qsTr("Restart")
                    enabled: sddm.canReboot
                    onTriggered: root.confirm("restart")
                }
                Controls.Action {
                    text: qsTr("Shut down")
                    enabled: sddm.canPowerOff
                    onTriggered: root.confirm("shutdown")
                }
                delegate: Basic.MenuItem {
                    font.pixelSize: root.px(12)
                    contentItem: Text {
                        text: parent.text
                        font: parent.font
                        color: parent.enabled ? root.limestone : Qt.darker(root.limestone, 1.7)
                        verticalAlignment: Text.AlignVCenter
                    }
                    background: Rectangle {
                        color: parent.highlighted ? Qt.lighter(root.surface, 1.5) : root.surface
                        border.color: root.limestone
                        border.width: parent.activeFocus ? 2 : 0
                    }
                }
                background: Rectangle {
                    radius: root.px(3)
                    color: root.surface
                    border.color: root.accent
                }
                onClosed: if (!confirmation.visible && !root.powerAction) power.forceActiveFocus()
            }
        }
    }

    function confirm(action) {
        root.powerAction = action
        Qt.callLater(() => confirmation.open())
    }

    Basic.Popup {
        id: confirmation
        objectName: "confirmation"
        anchors.centerIn: Controls.Overlay.overlay
        width: Math.min(root.width - 2 * root.margin, root.px(300))
        padding: root.px(16)
        modal: true
        focus: true
        closePolicy: Basic.Popup.CloseOnEscape

        background: Rectangle {
            color: root.surface
            border.color: root.accent
            radius: root.px(4)
        }
        contentItem: Column {
            spacing: root.px(12)
            Text {
                width: parent.width
                text: root.powerAction === "restart" ? qsTr("Restart this computer?") : qsTr("Shut down this computer?")
                font.pixelSize: root.px(14)
                color: root.limestone
                wrapMode: Text.WordWrap
            }
            Row {
                spacing: root.px(7)
                RealmButton {
                    id: cancel
                    objectName: "cancelPower"
                    unit: root.unit
                    surface: root.surface
                    accent: root.accent
                    limestone: root.limestone
                    text: qsTr("Cancel")
                    onClicked: confirmation.close()
                }
                RealmButton {
                    objectName: "confirmPower"
                    unit: root.unit
                    surface: root.surface
                    accent: root.accent
                    limestone: root.limestone
                    text: root.powerAction === "restart" ? qsTr("Restart") : qsTr("Shut down")
                    onClicked: {
                        const action = root.powerAction
                        confirmation.close()
                        if (action === "restart" && sddm.canReboot)
                            sddm.reboot()
                        else if (action === "shutdown" && sddm.canPowerOff)
                            sddm.powerOff()
                    }
                }
            }
        }
        onOpened: cancel.forceActiveFocus()
        onClosed: {
            root.powerAction = ""
            power.forceActiveFocus()
        }
    }

    Component.onCompleted: (account.text ? password : account).forceActiveFocus()
}
