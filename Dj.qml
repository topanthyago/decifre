import QtQuick

Rectangle {
    id: panel
    property bool pt: false
    required property var stateDJ
    color: "#f7141e29"; border.color: "#495567"; radius: 18

    function active(k) { return stateDJ.down?.includes(k) ?? false }
    function val(k) { return stateDJ.values?.[k] ?? -1 }

    component Label: Text {
        anchors.centerIn: parent
        color: "#e7f1ff"
        font { family: "Outfit"; pixelSize: 13; weight: Font.DemiBold }
    }
    Row {
        x: 17; y: 12
        spacing: 8
        Text { text: "Decifre DJ"; color: "white"; font { family: "Outfit"; pixelSize: 18; bold: true } }
        Text { text: (panel.pt ? "MIDI   /   último envio   ·   Deck " : "MIDI   /   last sent   ·   Deck ") + (panel.deck+1); color: "#acbed3"; font {family: "Outfit"; pixelSize: 13} y: 4 }
    }
    Text {
        anchors.right: parent.right; anchors.rightMargin: 17; y: 16
        text: (panel.pt ? "Copilot para voltar" : "Copilot to return"); color: "#acbed3"; font {family: "Outfit"; pixelSize: 13}
    }
    component Button: Rectangle {
        required property string code
        required property color tint
        required property string title
        property bool held: panel.active(code)
        radius: 7; color: held ? tint : "#253544"
        Label { text: parent.title; color: parent.held ? "#0d202b" : parent.tint }
    }
    component Fader: Rectangle {
        required property string code
        required property color tint
        required property string title
        property int v: panel.val(code)
        property real pos: (v < 0 ? 64 : v)/127
        radius: 7; color: "#223040"; width: 36
        Label { anchors.centerIn: undefined; anchors.horizontalCenter: parent.horizontalCenter; y: 5; text: parent.title; color: parent.tint; font.pixelSize: 11 }
        Rectangle {
            x: 16; y: 26; height: parent.height - 54; width: 4; radius: 2; color: "#101b27"
            Rectangle {
                x: -10; width: 24; height: 7; radius: 3
                y: (parent.parent.title === "BPM" ? parent.parent.pos : 1-parent.parent.pos)*parent.height-3
                color: parent.parent.v < 0 ? "#627182" : parent.parent.tint
            }
        }
        Label { anchors.centerIn: undefined; anchors.horizontalCenter: parent.horizontalCenter; y: parent.height-21; text: parent.v<0 ? "–" : parent.v }
    }
    property int deck: stateDJ.selected ?? 0
    property var colors: ["#69e4ce","#ffb779","#9cbfff","#efa9f9"]
    property color accent: colors[deck]
    Repeater {
        model: 4
        delegate: Rectangle {
            required property int index
            x: 15 + index*136; y: 43
            width: index===3 ? 72 : 132; height: 32; radius: 7
            color: index === panel.deck ? panel.accent : "#253544"
            Label {
                text: "Deck " + (parent.index+1)
                color: parent.index === panel.deck ? "#122531" : panel.colors[parent.index]
            }
        }
    }
    Repeater {
        model: panel.stateDJ.bank ?? []
        delegate: Rectangle {
            required property int index
            required property string modelData
            property var edges: [0,17,28,39,49,60,71,81,92,103,120]
            property string code: panel.deck+modelData
            property int value: panel.val(code)
            x: 15+4*edges[index]; y: 80; width: 4*(edges[index+1]-edges[index])-3; height: 50
            radius: 7
            color: value<0 && panel.active(code) ? panel.accent : "#243446"
            Rectangle {
                anchors.centerIn: parent
                width: parent.value<0 ? 0 : 13+23*parent.value/127
                height: width; radius: width/2; color: panel.accent
            }
            Label {
                text: parent.modelData==="sync" ? "SYNC" : parent.modelData==="loop" ? "4 ↻" : parent.modelData.slice(3)
                color: panel.active(parent.code) ? "#122531" : panel.accent
                font.pixelSize: parent.modelData==="sync" ? 11 : 15
            }
        }
    }
    Fader { x: 15; y: 136; height: 164; code: panel.deck+"pitch"; tint: panel.accent; title: "BPM" }
    Fader { x: 255; y: 136; height: 164; code: panel.deck+"volume"; tint: panel.accent; title: "VOL" }
    Fader { x: 299; y: 136; height: 164; code: panel.deck+"filter"; tint: panel.accent; title: "FX" }
    Rectangle {
        x: 74; y: 137; width: 162; height: 162; radius: 81
        color: "#0c1520"; border.width: 2; border.color: panel.active(panel.deck+"vinyl") ? panel.accent : "#394d60"
        Repeater {
            model: 3
            delegate: Rectangle {
                required property int index
                anchors.centerIn: parent; width: 143-index*15; height: width; radius: width/2
                color: "transparent"; border.color: "#304358"
            }
        }
        Item {
            anchors.fill: parent; rotation: panel.stateDJ.rotation?.[panel.deck] ?? 0
            Rectangle { x: 79; y: 4; width: 4; height: 43; radius: 2; color: panel.accent }
        }
        Rectangle {
            anchors.centerIn: parent; width: 65; height: 65; radius: 33; color: panel.accent
            Label { text: panel.deck+1; color: "#112331"; font.pixelSize: 27 }
        }
    }
    Repeater {
        model: 4
        delegate: Item {
            id: slot
            required property int index
            x: 339; y: 136+index*42; width: 153; height: 38
            Button { width: 73; height: 38; code: slot.index+"play"; title: (slot.index+1)+"  PLAY"; tint: panel.colors[slot.index] }
            Button { x: 76; width: 77; height: 38; code: slot.index+"cue"; title: (slot.index+1)+"  CUE"; tint: panel.colors[slot.index] }
        }
    }
    Button { x: 15; y: 306; width: 76; height: 35; code: panel.deck+"fone"; title: (panel.pt ? "FONE" : "PFL"); tint: panel.accent }
    Button { x: 416; y: 306; width: 76; height: 35; code: panel.deck+"fx"; title: "FX"; tint: panel.accent }
    Rectangle {
        x: 95; y: 306; width: 317; height: 35; radius: 8; color: "#223040"
        Rectangle { x: 14; y: 16; width: 289; height: 2; color: "#677d94" }
        Rectangle { x: 158; y: 6; width: 2; height: 22; color: "#677d94" }
        Rectangle {
            property int v: panel.val("0cross")
            x: 9+289*(v<0 ? 64 : v)/127; y: 4; width: 10; height: 26; radius: 3
            color: v<0 ? "#8392a5" : "white"
        }
    }
}
