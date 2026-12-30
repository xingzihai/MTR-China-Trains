// SPDX-License-Identifier: AGPL-3.0-only
// MTR China Trains / powered by xingzihai
// https://github.com/xingzihai/MTR-China-Trains
// Each NTE train type has its own Rhino scope. Keep only active stock resident.
var shared = {};
function resource(path) { return Resources.id("mtr:ct3/" + path); }
function readPlan(path) {
    return JSON.parse(String(Resources.readString(resource(path + ".json"))));
}
// Preserve the depot's stock list verbatim at the original length. For shorter
// consists, reserve the paired locomotive, a raised collector and a transition
// coach before sampling the remaining positions. Do not make duplicate cabs.
function sequence(plan,count) {
    var ids = plan.cars, n = ids.length, last = n-1;
    var list = [], length = 0, i;
    function add(j,id) {
        list.push({id:id || ids[j], length:plan.lengths[j], index:list.length});
        length += plan.lengths[j];
    }
    if (count < 1) return list;
    if (n === 1 || count === 1) {
        for (i = 0; i < count; i++) add(0);
    } else if (n === 2) {
        // Couple complete two-car sets. Only an odd extension needs a new
        // centre section derived from the non-driving half of its own cab car.
        for (i = 0; i < count-3; i += 2) { add(0); add(1); }
        add(0);
        if (count % 2) add(0,plan.infill || ids[0]+"_infill");
        add(1);
    } else if (count < n) {
        var chosen = [], paired = ids[1] === ids[0]+"_b";
        function reserve(k) {
            if (chosen.indexOf(k) < 0 && chosen.length < count) chosen.push(k);
        }
        reserve(0);
        if (paired) reserve(1);
        reserve(last);
        var priorities = [/_(?:panto|pan(?:_vip|_link|_row)?|sleep_up)$/, /_front$/, /_(?:mid_link|fold|sleep_down|bar_fold)$/];
        for (var p = 0; p < priorities.length; p++) {
            for (i = 1; i < last; i++) if (priorities[p].test(ids[i])) { reserve(i); break; }
        }
        while (chosen.length < count) {
            var best = -1, widest = 0;
            for (i = 1; i < last; i++) {
                var gap = n;
                for (var k = 0; k < chosen.length; k++) gap = Math.min(gap,Math.abs(i-chosen[k]));
                if (gap > widest) { best = i; widest = gap; }
            }
            reserve(best);
        }
        chosen.sort(function(a,b){return a-b;});
        for (i = 0; i < chosen.length; i++) add(chosen[i]);
    } else {
        // Lengthen with ordinary coaches, never a second B half of a loco.
        var extra = count-n, repeat = [];
        for (i = 1; i < last; i++) {
            if (/_(?:mid|sleep|yz25[gtk]|[a-z]+70)$/.test(ids[i])) repeat.push(i);
        }
        if (!repeat.length) repeat.push(Math.max(ids[1] === ids[0]+"_b" ? 2 : 1,Math.floor(last/2)));
        for (i = 0; i < n; i++) {
            add(i);
            var pos = repeat.indexOf(i);
            if (pos < 0) continue;
            var copies = Math.floor((pos+1)*extra/repeat.length)-Math.floor(pos*extra/repeat.length);
            for (var r = 0; r < copies; r++) add(i);
        }
    }
    // Native MTR3 has integer pitch. Keep short tram sets much nearer to
    // full scale by using up to 0.475 m of end clearance on the recommended
    // siding, symmetrically, never accumulating an error at individual joins.
    var logical = count*plan.pitch;
    var fitted = Math.max(logical-.95,Math.min(logical+.95,Math.max(.96*length,Math.min(1.04*length,logical))));
    var scale = fitted / length, cursor = (logical-fitted)/2;
    for (i = 0; i < count; i++) {
        var slot = list[i];
        slot.offset = (i+.5)*plan.pitch - (cursor + slot.length*scale/2);
        slot.scale = scale;
        slot.pitch = plan.pitch;
        slot.count = count;
        cursor += slot.length*scale;
    }
    return list;
}
// Interpolate model orientation over the actual offset along a curved track.
// Positive local Z points towards the previous slot. Use a wrapped heading
// difference, and ignore discontinuous / stale poses close to render limits.
function slotPose(m,train,s,i) {
    var off = s.offset, pitch = s.pitch;
    var j = off > 0 ? i-1 : i+1;
    if (j < 0 || j >= s.count) j = 2*i-j;
    if (Math.abs(off) > .001 && j >= 0 && j < s.count && train.lastCarRotation) {
        var a = train.lastCarRotation[i], b = train.lastCarRotation[j];
        if (a && b) {
            var yaw = b.y()-a.y(), slope = b.x()-a.x();
            yaw = Math.atan2(Math.sin(yaw),Math.cos(yaw));
            if (Math.abs(yaw) < 1.1 && Math.abs(slope) < .55) {
                var fraction = Math.max(-1,Math.min(1,off*(i-j)/pitch));
                m.translate(0,0,off/2);
                m.rotateY(yaw*fraction);
                m.rotateX(slope*fraction);
                m.translate(0,-1,off/2);
                return;
            }
        }
    }
    m.translate(0,-1,off);
}
function buildCar(info, scale, meshes, refs) {
    var buckets = {};
    for (var si = 0; si < info.shapes.length; ++si) {
        var shape = info.shapes[si];
        var filename = shape[0];
        if (!meshes[filename]) meshes[filename] = ModelManager.loadPartedRawModel(Resources.manager(),resource(filename),null);
        var groups = meshes[filename];
        if (--refs[filename] === 0) delete meshes[filename];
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
    return {batches:batches, screen:info.screen, dial:info.dial, motion:info.motion, fit:info.fit, gangways:info.gangways, users:0};
}
function create(ctx,state,train) {
    var plan = readPlan("trains/" + ctKey);
    state.slots = sequence(plan,train.trainCars());
    state.cars = {};
    state.screens = {};
    state.tick = 0;
    state.label = plan.label;
    // One creation-local cache: reuse parsed OBJ groups across cars, and
    // release each immediately after its final mount. No raw meshes survive.
    var infos = {}, meshes = {}, refs = {};
    for (var t = 0; t < state.slots.length; ++t) {
        var x = state.slots[t];
        if (shared[x.id+"/"+x.scale] || infos[x.id]) continue;
        var info = infos[x.id] = readPlan("cars/"+x.id);
        for (var b = 0; b < info.shapes.length; ++b) {
            var file = info.shapes[b][0];
            refs[file] = (refs[file] || 0) + 1;
        }
    }
    for (var i = 0; i < state.slots.length; ++i) {
        var s = state.slots[i];
        if (state.cars[s.id]) continue;
        var key = s.id + "/" + s.scale;
        if (!shared[key]) shared[key] = buildCar(infos[s.id],s.scale,meshes,refs);
        var car = shared[key];
        car.users++;
        state.cars[s.id] = car;
        if (car.dial) attachDial(state,s);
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
function doorStroke(motion,progress) {
    // NTE doorValue is clamped to [0,1]. Match the native MTR4 curves.
    var t = Math.min(1,progress/(motion === "PLUG_SLOW_2" ? .75 : .5));
    if (motion === "STANDARD") return {bias:0,out:0,slide:(1-Math.cos(t*Math.PI))/2};
    return {bias:.003125,out:Math.min(1,20*progress),slide:Math.sin(t*Math.PI/2)};
}
function render(ctx,state,train) {
    if (!state.slots) return;
    var doors = readDoorState(train,state.slots.length);
    if (state.board && state.tick++ % 12 === 0) updateDisplay(state,train,doors);
    if (state.dial) updateDial(state,train,doors);
    var progress = Math.max(0,Math.min(1,train.doorValue()));
    var plug = doorStroke("PLUG_FAST",progress);
    var slow = doorStroke("PLUG_SLOW_2",progress);
    var pocket = doorStroke("STANDARD",progress);
    var route = train.isOnRoute() ? (train.isReversed() ? "ON_ROUTE_BACKWARDS" : "ON_ROUTE_FORWARDS") : "AT_DEPOT";
    var m = new Matrices();
    for (var i = 0; i < state.slots.length; i++) {
        var s = state.slots[i], car = state.cars[s.id], batches = car.batches;
        var move = car.motion === "STANDARD" ? pocket : car.motion === "PLUG_SLOW_2" ? slow : plug;
        var left = train.doorLeftOpen[i], right = train.doorRightOpen[i];
        m.pushPose();
        slotPose(m,train,s,i);
        for (var j = 0; j < batches.length; ++j) {
            var b = batches[j];
            if (!matchesSignal(b.condition,route,doors,i)) continue;
            if (b.dx) {
                var open = b.dx > 0 ? left : right;
                m.pushPose();
                m.translate((b.dx > 0 ? 1 : -1)*move.bias + (open ? b.dx*move.out : 0),0,open ? b.dz*move.slide : 0);
            }
            ctx.drawCarModel(b.holder,i,m);
            if (b.dx) m.popPose();
        }
        if (state.dials && state.dials[s.id]) ctx.drawCarModel(state.dials[s.id],i,m);
        if (state.screens[s.id]) ctx.drawCarModel(state.screens[s.id],i,m);
        m.popPose();
    }
    drawJoints(ctx,state,train);
}
function dispose(ctx,state,train) {
    disposeJoints(ctx,state,train);
    for (var id in state.cars) {
        var car = state.cars[id];
        if (--car.users === 0) {
            for (var i = 0; i < car.batches.length; ++i) car.batches[i].holder.close();
            delete shared[id + "/" + state.slots[0].scale];
        }
    }
    for (var key in state.screens) state.screens[key].close();
    if (state.board) state.board.close();
    if (state.dial) closeDial(state);
}
