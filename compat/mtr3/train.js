// SPDX-License-Identifier: AGPL-3.0-only
// MTR China Trains / powered by xingzihai
// https://github.com/xingzihai/MTR-China-Trains
// Each NTE train type has its own Rhino scope. Keep only active stock resident.
var shared = {};
function resource(path) { return Resources.id("mtr:ct3/" + path); }
function readPlan(path) {
    return JSON.parse(String(Resources.readString(resource(path + ".json"))));
}
function sequence(plan, count) {
    var last = plan.cars.length - 1, list = [], length = 0;
    for (var i = 0; i < count; i++) {
        // Preserve both ends, including on shorter depot sidings.
        var j = i === 0 ? 0 : i === count - 1 ? last :
            last <= 1 ? 0 : 1 + Math.floor((i - 1) * (last - 1) / (count - 2));
        list.push({id:plan.cars[j], length:plan.lengths[j]});
        length += plan.lengths[j];
    }
    // MTR3 uses integer pitch. Distribute the rounding error over the consist,
    // retaining the different proportions of short locomotives and long coaches.
    var scale = count * plan.pitch / length, cursor = 0;
    for (var k = 0; k < count; k++) {
        var slot = list[k];
        slot.offset = (k + 0.5) * plan.pitch - (cursor + slot.length / 2) * scale;
        slot.scale = scale;
        cursor += slot.length;
    }
    return list;
}
function buildCar(id, scale) {
    var info = readPlan("cars/" + id), buckets = {}, groups = {}, filename = "";
    for (var si = 0; si < info.shapes.length; ++si) {
        var shape = info.shapes[si];
        if (filename !== shape[0]) {
            filename = shape[0];
            groups = ModelManager.loadPartedRawModel(Resources.manager(), resource(filename), null);
        }
        var tex = resource(shape[1]);
        for (var j = 0; j < shape[2].length; ++j) {
            var part = shape[2][j], key = [part[2],part[3],part[4]].join("/");
            if (!buckets[key]) buckets[key] = {raw:new RawModel(), condition:part[2], dx:part[3], dz:part[4]*scale};
            var target = buckets[key].raw;
            for (var g = 0; g < part[0].length; ++g) {
                var name = part[0][g], model = groups.get(name);
                if (model == null) throw new Error(filename + " missing " + name);
                // Copies are necessary when a bogie or a door seal is mounted twice.
                var src = model.copy();
                src.applyUVMirror(false,true);
                src.replaceAllTexture(tex);
                src.setAllRenderType(name.indexOf("pane_") === 0 ? "interiortranslucent" : part[1]);
                for (var j2 = 0; j2 < part[5].length; ++j2) {
                    var pos = part[5][j2];
                    var instance = j2 + 1 === part[5].length ? src : src.copy();
                    if (pos[0] < 0) instance.applyScale(-1,1,-1);
                    instance.applyTranslation(pos[1],pos[2],pos[3]);
                    target.append(instance);
                }
            }
        }
    }
    var batches = [];
    for (var tag in buckets) {
        var b = buckets[tag];
        b.raw.applyScale(1,1,scale);
        b.holder = new DynamicModelHolder();
        b.holder.uploadLater(b.raw);
        delete b.raw;
        batches.push(b);
    }
    return {batches:batches, screen:info.screen, users:0};
}
function create(ctx,state,train) {
    var plan = readPlan("trains/" + ctKey);
    state.slots = sequence(plan,train.trainCars());
    state.cars = {};
    state.screens = {};
    state.tick = 0;
    state.label = plan.label;
    for (var i = 0; i < state.slots.length; ++i) {
        var s = state.slots[i];
        if (state.cars[s.id]) continue;
        var key = s.id + "/" + s.scale;
        if (!shared[key]) shared[key] = buildCar(s.id,s.scale);
        var car = shared[key];
        car.users++;
        state.cars[s.id] = car;
        if (car.screen) {
            if (!state.board) state.board = new GraphicsTexture(512,12*64);
            var model = ModelManager.loadRawModel(Resources.manager(),resource("pis/" + s.id + ".obj"),null).copy();
            model.applyScale(1,1,s.scale);
            model.replaceAllTexture(state.board.identifier);
            model.setAllRenderType("lighttranslucent");
            var screen = new DynamicModelHolder();
            screen.uploadLater(model);
            state.screens[s.id] = screen;
        }
    }
}
function firstPart(value) {
    return value == null ? "" : String(value).split("||")[0].split("|")[0].trim();
}
function updateDisplay(state,train) {
    var route = "", destination = "回库", next = "", line = 0x27bcbf;
    if (train.isOnRoute()) {
        destination = "运行中";
        var stops = train.getThisRoutePlatforms(), index = train.getThisRoutePlatformsNextIndex();
        if (index >= 0 && index < stops.size()) {
            var stop = stops.get(index);
            if (stop.route) {
                route = firstPart(stop.route.name);
                line = stop.route.color & 0xffffff;
            }
            if (stop.station) next = firstPart(stop.station.name);
            destination = firstPart(stop.destinationName) || (stop.destinationStation ? firstPart(stop.destinationStation.name) : next);
        }
    }
    var text = [route,destination,next,destination,route,destination,route,destination,next,destination,next];
    var signature = text.join("/") + line;
    if (state.last === signature) return;
    var g = state.board.graphics;
    g.setComposite(java.awt.AlphaComposite.Clear);
    g.fillRect(0,0,512,768);
    g.setComposite(java.awt.AlphaComposite.SrcOver);
    g.setFont(Resources.getSystemFont("Noto Sans").deriveFont(44.0));
    var metrics = g.getFontMetrics();
    var aspect = [2,5.33,4.67,4,1.67,4,1.8,4,4,6,6];
    for (var t = 0; t < text.length; t++) {
        var word = text[t];
        if (!word) continue;
        g.setColor(new java.awt.Color(t === 0 || t === 4 ? 0x97e2f7 : t === 3 || t === 9 ? 0xa9f2e0 : 0xffca73));
        var size = Math.max(1,metrics.stringWidth(word));
        var sx = Math.min(8/aspect[t],488/size);
        var transform = g.getTransform();
        g.translate(256,64*t+32);
        g.scale(sx,1);
        g.drawString(word,Math.round(-size/2),Math.round((metrics.getAscent()-metrics.getDescent())/2));
        g.setTransform(transform);
    }
    g.setColor(new java.awt.Color(line));
    g.fillOval(8,708,496,56);
    state.board.upload();
    state.last = signature;
}
function render(ctx,state,train) {
    if (!state.slots) return;
    if (state.board && state.tick++ % 12 === 0) updateDisplay(state,train);
    var progress = Math.max(0,Math.min(1,train.doorValue()));
    var out = Math.min(1,10*progress), slide = Math.sin(progress*Math.PI/2);
    var route = train.isOnRoute() ? (train.isReversed() ? "ON_ROUTE_BACKWARDS" : "ON_ROUTE_FORWARDS") : "AT_DEPOT";
    var m = new Matrices();
    for (var i = 0; i < state.slots.length; i++) {
        var s = state.slots[i], batches = state.cars[s.id].batches;
        var left = train.doorLeftOpen[i], right = train.doorRightOpen[i];
        var door = (progress > 0 && (left || right)) ? "DOORS_OPENED" : "DOORS_CLOSED";
        m.pushPose();
        m.translate(0,-1,s.offset);
        for (var j = 0; j < batches.length; ++j) {
            var b = batches[j];
            if (b.condition && b.condition !== route && b.condition !== door) continue;
            if (b.dx) {
                var open = b.dx > 0 ? left : right;
                m.pushPose();
                m.translate((b.dx > 0 ? 1 : -1)*0.003125 + (open ? b.dx*out : 0),0,open ? b.dz*slide : 0);
            }
            ctx.drawCarModel(b.holder,i,m);
            if (b.dx) m.popPose();
        }
        if (state.screens[s.id]) ctx.drawCarModel(state.screens[s.id],i,m);
        m.popPose();
    }
}
function dispose(ctx,state,train) {
    for (var id in state.cars) {
        var car = state.cars[id];
        if (--car.users === 0) {
            for (var i = 0; i < car.batches.length; ++i) car.batches[i].holder.close();
            delete shared[id + "/" + state.slots[0].scale];
        }
    }
    for (var key in state.screens) state.screens[key].close();
    if (state.board) state.board.close();
}
