// Cada volta tem 360 passos. O CC relativo é centrado em 64.
var DecifreDJ = {};
DecifreDJ.active = [false, false, false, false];
DecifreDJ.init = function() {};
DecifreDJ.touch = function(channel, control, value, status, group) {
    var index = Number(group.charAt(8)) - 1;
    if (value > 0 && !DecifreDJ.active[index]) {
        engine.scratchEnable(index + 1, 360, 33 + 1/3, 1/8, 1/256, false);
    } else if (!value && DecifreDJ.active[index]) {
        engine.scratchDisable(index + 1, true);
    }
    DecifreDJ.active[index] = value > 0;
};
DecifreDJ.turn = function(channel, control, value, status, group) {
    var index = Number(group.charAt(8)) - 1;
    if (DecifreDJ.active[index]) engine.scratchTick(index + 1, value - 64);
};
DecifreDJ.shutdown = function() {
    for (var deck = 1; deck <= 4; deck++) {
        DecifreDJ.touch(deck - 1, 48, 0, 143 + deck, "[Channel" + deck + "]");
    }
};
