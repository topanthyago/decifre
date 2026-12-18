import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import QtQuick

ShellRoot {
    id: root
    property bool pt: info.language === "pt-BR"
    property var info: ({mode:"swipe", kind:"idle", near:24, wide:48, points:[]})
    property var trail: []
    property string activeKey: ""
    property string lastLabel: ""
    property color accent: info.training ? "#ffc673" : info.kind === "key" || info.kind === "idle" ? "#76ead0" : "#91baff"
    property bool writing: info.mode === "swipe"
    property string fontName: "Outfit"
    Socket {
        id: stream
        path: Quickshell.env("XDG_RUNTIME_DIR") + "/decifre-previa.sock"
        connected: true
        parser: SplitParser {
            onRead: data => {
                let state = JSON.parse(data)
                if (state.kind === "idle") {
                    if (root.info.kind !== "idle") fade.restart()
                    if (state.mode !== root.info.mode || state.training !== root.info.training) root.erase()
                } else {
                    fade.stop()
                    if (root.info.kind !== state.kind) root.erase()
                    root.lastLabel = state.label
                    root.activeKey = state.key
                    if (state.points.length === 1) {
                        root.trail = root.trail.slice(-70).concat([state.points[0]])
                    }
                }
                root.info = state
                ink.requestPaint()
            }
        }
    }
    function erase() {
        trail = []; activeKey = ""; lastLabel = ""
        ink.requestPaint()
    }
    Timer { id: fade; interval: 460; onTriggered: root.erase() }
    PanelWindow {
        visible: root.writing && !!root.info.preview
    screen: Quickshell.screens.find(s => s.name === "eDP-1") ?? Quickshell.screens[0]
    anchors { right: true; bottom: true }
    margins { right: 22; bottom: 75 }
    implicitWidth: 458
    implicitHeight: 326
    exclusionMode: ExclusionMode.Ignore
    WlrLayershell.namespace: "decifre-previa"
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
    mask: Region {}
    color: "transparent"
    Rectangle {
        anchors.fill: parent
        radius: 21
        color: "#f418202d"
        border.color: "#495567"
        border.width: 1
        Row {
            x: 20; y: 14; spacing: 9
            Rectangle { width: 9; height: 9; radius: 5; color: root.accent; anchors.verticalCenter: parent.verticalCenter }
            Text { text: root.info.training ? (root.pt ? "Treino" : "Practice") : root.writing ? "Swipe" : root.info.mode === "ponteiro" ? (root.pt ? "Ponteiro" : "Pointer") : (root.pt ? "Desligado" : "Off")
                font { family: root.fontName; pixelSize: 18; weight: Font.DemiBold } color: "#f6f9ff" }
            Text { anchors.verticalCenter: parent.verticalCenter; text: root.lastLabel ? "  /  " + root.lastLabel : ""
                font { family: root.fontName; pixelSize: 15 } color: root.accent }
        }
        Text { anchors.right: parent.right; anchors.rightMargin: 20; y: 16
            text: root.info.gap ? root.info.gap + " mm" : root.activeKey || "Decifre"
            color: root.activeKey || root.info.gap ? root.accent : "#b5c3d8"
            font { family: root.fontName; pixelSize: 16; weight: Font.DemiBold } }
        Item {
            id: board
            x: 14; y: 47; width: 430; height: 234; opacity: root.writing ? 1 : .45
            Repeater {
                model: root.info.kind === "symbols" ? root.info.altRows : (root.info.rows ?? [])
                delegate: Item {
                    id: line
                    required property string modelData
                    required property int index
                    y: index * 71.76 + 23
                    x: (430 - modelData.length * 39.56)/2
                    Repeater {
                        model: line.modelData.length
                        delegate: Rectangle {
                            required property int index
                            property string letter: line.modelData.charAt(index)
                            x: index * 39.56 + 1.8; y: 2
                            width: 36; height: 40; radius: 8
                            color: root.activeKey === letter ? root.accent : "#303c50"
                            Text { anchors.centerIn: parent; text: parent.letter
                                color: root.activeKey === text ? "#0b2430" : "#ecf2fa"
                                font { family: root.fontName; pixelSize: 18; weight: Font.DemiBold } }
                        }
                    }
                }
            }
            Repeater {
                model: 2
                delegate: Rectangle {
                    required property int index
                    property bool selected: index === 0 ? !!root.info.caseMode || ["⇧","⇪"].includes(root.activeKey) : root.activeKey === "↵"
                    x: index === 0 ? 1 : 355; y: 162; width: 74; height: 46; radius: 8
                    color: selected ? root.accent : "#293448"
                    Text { anchors.centerIn: parent
                        text: parent.index === 1 ? "↵" : root.info.caseMode === "caps" ? "⇪ Caps" : "⇧ Shift"
                        color: parent.selected ? "#0b2430" : "#ecf2fa"
                        font { family: "DejaVu Sans"; pixelSize: parent.index === 1 ? 20 : 14; weight: Font.DemiBold }
                    }
                }
            }
            Repeater {
                model: ["⇥","⇧↵"]
                delegate: Rectangle {
                    required property int index
                    required property string modelData
                    x: index === 0 ? 0 : 393; y: 97; width: 37; height: 40; radius: 7
                    property bool escapeActive: index === 0 && root.activeKey === "Esc"
                    property bool selected: root.activeKey === modelData || escapeActive
                    color: selected ? root.accent : "#293448"
                    Text { anchors.centerIn: parent; anchors.verticalCenterOffset: parent.index === 0 ? -7 : 0
                        text: parent.modelData
                        color: parent.selected ? "#0b2430" : "#ecf2fa"
                        font { family: "DejaVu Sans"; pixelSize: 15; weight: Font.DemiBold }
                    }
                    Text { anchors.centerIn: parent; anchors.verticalCenterOffset: 9
                        visible: parent.index === 0
                        text: "Esc"
                        color: parent.selected ? "#0b2430" : "#b7cce6"
                        font { family: "DejaVu Sans"; pixelSize: 11; bold: parent.escapeActive }
                    }
                }
            }
            Repeater {
                model: 4
                delegate: Rectangle {
                    required property int index
                    property bool selected: root.info.kind === "key" && root.activeKey === (index === 3 ? "⌫" : String(index + 1))
                    property string word: root.info.choices?.[index] ?? ""
                    x: index === 0 ? 0 : (index * 34 - 1.5) * 430 / 117 + 2
                    width: (index === 3 ? 430 : ((index + 1) * 34 - 1.5) * 430 / 117 - 2) - x
                    height: 23; radius: 6
                    color: selected ? root.accent : "#233344"
                    Text {
                        anchors.centerIn: parent
                        width: parent.width - 10
                        horizontalAlignment: Text.AlignHCenter
                        text: parent.index === 3 ? "⌫" : (parent.index + 1) + (parent.word ? "   " + parent.word : "")
                        textFormat: Text.PlainText
                        elide: Text.ElideRight
                        color: parent.selected ? "#0b2430" : parent.word ? root.accent : "#a4b6cc"
                        font { family: root.fontName; pixelSize: 14; weight: Font.DemiBold }
                    }
                }
            }
            Repeater {
                model: [",", "␣", "."]
                delegate: Rectangle {
                    required property int index
                    required property string modelData
                    property var stops: [1.5,20,100,118.5]
                    property bool selected: root.activeKey === modelData || (index === 1 && root.lastLabel === "Cursor")
                    x: (stops[index]-1.5)*430/117 + 1.5
                    y: 211; width: (stops[index+1]-stops[index])*430/117 - 3
                    height: 23; radius: 6
                    color: selected ? root.accent : "#233344"
                    Text {
                        anchors.centerIn: parent
                        text: parent.index === 1 ? "← ↑   ␣   ↓ →     123 / ?     ②" : parent.modelData
                        color: parent.selected ? "#0b2430" : "#ecf2fa"
                        font { family: "DejaVu Sans"; pixelSize: 16; weight: Font.DemiBold }
                    }
                }
            }
            Canvas {
                id: ink
                anchors.fill: parent
                onPaint: {
                    const ctx = getContext("2d")
                    ctx.reset()
                    function px(pt) {return pt[0]*width/117}
                    function py(pt) {return pt[1]*height/72}
                    function stroke(points, color, thickness) {
                        if (points.length < 2) return
                        ctx.beginPath()
                        ctx.moveTo(px(points[0]),py(points[0]))
                        for (let i=1; i<points.length; i++) ctx.lineTo(px(points[i]),py(points[i]))
                        ctx.lineWidth=thickness; ctx.lineCap="round"; ctx.lineJoin="round"
                        ctx.strokeStyle=color; ctx.stroke()
                    }
                    stroke(root.trail,"#bc61e6cb",5)
                    stroke(root.info.points,"#a694baff",2)
                    for (const point of root.info.points) {
                        ctx.beginPath()
                        ctx.arc(px(point),py(point),9,0,Math.PI*2)
                        ctx.fillStyle="#15384a"; ctx.fill()
                        ctx.strokeStyle=root.accent; ctx.lineWidth=3; ctx.stroke()
                    }
                }
            }
        }
        Text {
            x: 22; y: 290
            text: !root.writing ? (root.info.mode === "ponteiro" ? (root.pt ? "Copilot para voltar ao Swipe" : "Press Copilot to return to Swipe") : (root.pt ? "Copilot para retomar o último modo" : "Press Copilot to resume the last mode")) :
                root.info.training ? (root.pt ? "Treino sem saída    ·    Super + Alt + F8 para sair" : "Practice mode    ·    Super + Alt + F8 to exit") :
                !root.info.gestures ? (root.pt ? "Gestos desativados  ·  só escrita" : "Gestures off  ·  typing only") :
                "Mouse ≤ " + root.info.near + (root.pt ? " mm     ·     Navegação     ·     Rolagem ≥ " : " mm     ·     Navigation     ·     Scroll ≥ ") + root.info.wide + " mm"
            color: "#becbe0"; font { family: root.fontName; pixelSize: 14 }
        }
    }
}
    PanelWindow {
        id: picks
        screen: Quickshell.screens.find(s => s.name === "eDP-1") ?? Quickshell.screens[0]
        property var words: root.info.choices ?? []
        visible: root.writing && words.length > 0
        anchors.bottom: true
        margins.bottom: 64
        implicitWidth: choicesRow.implicitWidth + 12
        implicitHeight: 56
        color: "transparent"
        exclusionMode: ExclusionMode.Ignore
        WlrLayershell.namespace: "decifre-sugestoes"
        WlrLayershell.layer: WlrLayer.Overlay
        WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
        Rectangle {
            anchors.fill: parent
            radius: 16
            color: "#141e29"
            border.color: "#485567"
            Row {
                id: choicesRow
                anchors.centerIn: parent
                spacing: 5
                Repeater {
                    model: picks.words
                    delegate: Rectangle {
                        id: suggestion
                        required property int index
                        required property string modelData
                        width: Math.min(240,Math.max(125,word.implicitWidth+58))
                        height: 44
                        radius: 11
                        color: mouse.containsMouse ? "#395565" : "#233445"
                        Text {
                            x: 13; anchors.verticalCenter: parent.verticalCenter
                            text: suggestion.index+1; color: "#76ead0"
                            font { family: root.fontName; pixelSize: 16; bold: true }
                        }
                        Text {
                            id: word
                            x: 36; width: parent.width-48
                            anchors.verticalCenter: parent.verticalCenter
                            text: suggestion.modelData; textFormat: Text.PlainText
                            elide: Text.ElideRight; color: "#f4f8ff"
                            font { family: root.fontName; pixelSize: 19; weight: Font.DemiBold }
                        }
                        MouseArea {
                            id: mouse
                            anchors.fill: parent; hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: Quickshell.execDetached([Quickshell.env("DECIFRE_BIN"),
                                "--escolher:" + (suggestion.index+1) + ":" + root.info.ticket])
                        }
                    }
                }
            }
        }
    }
    PanelWindow {
        screen: Quickshell.screens.find(s => s.name === "eDP-1") ?? Quickshell.screens[0]
        visible: root.info.mode === "dj" && !!root.info.preview
        anchors { right: true; bottom: true }
        margins { right: 22; bottom: 66 }
        implicitWidth: 510; implicitHeight: 356
        exclusionMode: ExclusionMode.Ignore
        WlrLayershell.namespace: "decifre-dj"
        WlrLayershell.layer: WlrLayer.Overlay
        WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
        mask: Region {}
        color: "transparent"
        Dj { pt: root.pt; anchors.fill: parent; stateDJ: root.info.dj ?? ({}) }
    }
}
