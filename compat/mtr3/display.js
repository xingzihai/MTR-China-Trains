// SPDX-License-Identifier: AGPL-3.0-only
// MTR China Trains / powered by xingzihai
// NTE 0.5.2: TrainWrapper exposes one door stroke and a side mask per car.
// Read each once. Keep the cab interlock on "open" while *any* car is open.
function readDoorState(train, count) {
    var moving = train.doorValue() > 0, left = train.doorLeftOpen, right = train.doorRightOpen;
    var doors = {left:left, right:right, moving:moving, any:false};
    if (moving) {
        for (var k=0; k<count; k++) {
            if (left[k] || right[k]) { doors.any = true; break; }
        }
    }
    return doors;
}
function matchesSignal(condition, route, doors, i) {
    if (!condition || condition === route) return true;
    switch (condition) {
        case "DOORS_OPENED_LEFT": return doors.moving && !!doors.left[i];
        case "DOORS_OPENED_RIGHT": return doors.moving && !!doors.right[i];
        case "DOORS_OPENED_ALL": return doors.any;
        case "DOORS_CLOSED_ALL": return !doors.any;
        case "DOORS_OPENED": return doors.moving && !!(doors.left[i] || doors.right[i]);
        case "DOORS_CLOSED": return !(doors.moving && (doors.left[i] || doors.right[i]));
    }
    return false;
}
// In MTR, | separates translations, || starts the non-public suffix.
function ctWords(value) {
    if (value == null) return [];
    var words = String(value).split("||")[0].split("|"), out = [];
    for (var k=0; k<words.length; ++k) {
        var s = words[k].replace(/§[0-9a-fk-or]/gi,"").trim();
        if (s && s !== "\\reset" && s !== "\\r") out.push(s);
    }
    return out;
}
function ctLanguage(words, phase) {
    return words.length ? words[phase % words.length] : "";
}
// MTR 3 stores explicit codes under lightRailRouteNumber. Where this field
// is unset, only take a short service code; never squeeze an entire route
// name or a station pair into a two-character number box.
function ctCode(route, phase) {
    if (!route) return "";
    var number = ctLanguage(ctWords(route.lightRailRouteNumber),phase);
    if (number) return number;
    var labels = ctWords(route.name), shortName = "";
    for (var k=0; k<labels.length; ++k) {
        var s = labels[k], m;
        m = s.match(/(?:^|[^a-z0-9])([a-z]{0,3}\d{1,5}[a-z]?)(?![a-z0-9])(?![号號]?航站楼|[号號]?航站樓)/i);
        if (m) return m[1];
        m = s.match(/([零一二三四五六七八九十]+)[号號]?[线線]/);
        if (m) {
            var name = m[1], cn = "零一二三四五六七八九";
            var t = name.indexOf("十");
            if (t >= 0 && name.length <= 3)
                return String((t ? cn.indexOf(name.charAt(0)) : 1)*10 +
                    (name.length > t+1 ? cn.indexOf(name.charAt(t+1)) : 0));
            if (name.length === 1) return String(cn.indexOf(name));
        }
        if (/^[A-Z]{1,4}$/.test(s)) shortName = s;
    }
    return shortName;
}
function ctInformation(train, phase) {
    var local = /^(hkm|hkq|hkt2|hkt|lr5|lr1|emu3000|emu900|emu800|tw700t|temu1000|temu2000|tp301|tp381|khred|tcgreen|tpbr|tpyel|khlrt|dhlrt|tyexp|tyloc)$/.test(ctKey);
    var dest = local ? "回庫" : "回库", next = "", code = "", line = 0x27bcbf;
    if (train.isOnRoute()) {
        dest = local ? "運行中" : "运行中";
        var stops = train.getThisRoutePlatforms(), i = train.getThisRoutePlatformsNextIndex();
        if (i >= 0 && i < stops.size()) {
            var stop = stops.get(i);
            if (stop.route) {
                code = ctCode(stop.route,phase);
                line = stop.route.color & 0xffffff;
            }
            if (stop.station) next = ctLanguage(ctWords(stop.station.name),phase);
            // Preserve route overrides (including circular services). Never
            // mislabel the very next stop as the destination on sparse maps.
            var destination = ctWords(stop.destinationName);
            if (!destination.length && stop.destinationStation)
                destination = ctWords(stop.destinationStation.name);
            if (destination.length) dest = ctLanguage(destination,phase);
        }
    }
    return {code:code, destination:dest, next:next, color:line};
}
function ctSmooth(g) {
    var hints = java.awt.RenderingHints;
    g.setRenderingHint(hints.KEY_TEXT_ANTIALIASING,hints.VALUE_TEXT_ANTIALIAS_ON);
    g.setRenderingHint(hints.KEY_ANTIALIASING,hints.VALUE_ANTIALIAS_ON);
}
function updateDisplay(state,train,doors) {
    var now = Date.now();
    if (state.languageStart == null) state.languageStart = now;
    var info = ctInformation(train, Math.floor((now-state.languageStart)/4500));
    var route=info.code, dest=info.destination, next=info.next;
    var signature = JSON.stringify([route,dest,next,info.color]);
    if (state.last === signature) return;
    var text = [route,dest,next,dest,route,dest,route,dest,next,dest,next];
    var enamel = ctKey === "25b" || ctKey === "df4d";
    var plateau = ctKey === "qz25t";
    var blue = /^(25g|25k|25t|hxd3d|hxd3c|hxd1d|ss8|ss9g|df11|df11g)$/.test(ctKey);
    if (enamel || plateau || blue) {
        if (!text[0]) text[0] = "—";
        if (!train.isOnRoute()) text[1] = "回送";
    }
    var g = state.board.graphics;
    g.setComposite(java.awt.AlphaComposite.Clear);
    g.fillRect(0,0,512,768);
    g.setComposite(java.awt.AlphaComposite.SrcOver);
    if (!state.pisFont) {
        ctSmooth(g);
        state.pisFont = Resources.getSystemFont("Noto Sans").deriveFont(44.0);
    }
    g.setFont(state.pisFont);
    var metrics = g.getFontMetrics();
    var aspect = [2,5.33,4.67,4,1.67,4,1.8,4,4,6,6];
    if (enamel || plateau) { aspect[0]=2.5; aspect[1]=5.75; }
    if (blue) { aspect[0]=3; aspect[1]=5.667; }
    for (var t = 0; t < text.length; t++) {
        var word = text[t];
        if (!word) continue;
        var colour = (t === 0 || t === 4) ? 0x97e2f7 : (t === 3 || t === 9) ? 0xa9f2e0 : 0xffca73;
        if (enamel && t < 2) colour = 0x243e65;
        if (blue && t < 2) colour = 0xeef4e1;
        if (plateau && t < 3) colour = t === 2 ? 0xffc470 : 0xffbd5d;
        g.setColor(new java.awt.Color(colour));
        var size = Math.max(1,metrics.stringWidth(word));
        var sx = Math.min(8/aspect[t],488/size);
        var transform = g.getTransform();
        g.translate(256,64*t+32);
        g.scale(sx,1);
        g.drawString(word,Math.round(-size/2),Math.round((metrics.getAscent()-metrics.getDescent())/2));
        g.setTransform(transform);
    }
    g.setColor(new java.awt.Color(info.color));
    g.fillOval(8,708,496,56);
    state.board.upload();
    state.last = signature;
}
// A small, independent GPU texture keeps speed changes from re-uploading the
// 512 x 768 passenger information board. Both cabs use the same live train.
function attachDial(state,slot) {
    if (!state.dial) {
        state.dials = {};
        state.dial = new GraphicsTexture(216,160);
        ctSmooth(state.dial.graphics);
        state.speedFont = new java.awt.Font("Dialog",1,88);
        state.modeFont = new java.awt.Font("Dialog",1,25);
        state.unitFont = new java.awt.Font("Dialog",0,27);
    }
    var model = ModelManager.loadRawModel(Resources.manager(),resource("pis/"+slot.id+"_dmi.obj"),null).copy();
    model.applyScale(1,1,slot.scale);
    model.replaceAllTexture(state.dial.identifier);
    model.setAllRenderType("light");
    var holder = new DynamicModelHolder();
    holder.uploadLater(model);
    state.dials[slot.id] = holder;
}
function ctCentre(g,font,word,x,y,colour) {
    g.setFont(font);
    g.setColor(new java.awt.Color(colour));
    g.drawString(word,Math.round(x-g.getFontMetrics().stringWidth(word)*.5),y);
}
function updateDial(state,train,doors) {
    var now = Date.now();
    if (state.dialUntil > now) return;
    // MTR 3 Train.getSpeed() is in blocks/tick. RailType divides km/h
    // by 3.6 and then by 20. This is measured speed, never a preset.
    state.dialUntil = now + (train.isClientPlayerRiding() ? 80 : 600);
    var actual = Math.abs(Number(train.speed())) * 72;
    var speed = isFinite(actual) && actual < 1000 ? String(Math.round(actual)) : "--";
    var mode = train.isCurrentlyManual() ? "MAN" : "AUTO";
    var signature = speed+" "+mode;
    if (state.dialText === signature) return;
    var g = state.dial.graphics;
    g.setColor(new java.awt.Color(0x0e2234));
    g.fillRect(0,0,216,160);
    ctCentre(g,state.speedFont,speed,108,78,0xf4fffd);
    ctCentre(g,state.unitFont,"km/h",108,111,0x8adbeb);
    g.setColor(new java.awt.Color(0x254256));
    g.fillRoundRect(46,119,124,36,10,10);
    ctCentre(g,state.modeFont,mode,108,146,mode === "MAN" ? 0xffd381 : 0x78efd1);
    state.dial.upload();
    state.dialText = signature;
}
function closeDial(state) {
    for (var key in state.dials) state.dials[key].close();
    state.dial.close();
}
