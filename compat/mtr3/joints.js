// SPDX-License-Identifier: AGPL-3.0-only
// NTE 0.5.2 submits connection index zero at every join. Car-local models
// instead let us leave locomotive couplers open and vary carriage lengths.
// No meshes or textures are regenerated per frame.
var jointLibrary = null;
function acquireJoints() {
    var parts = ModelManager.loadPartedRawModel(Resources.manager(),resource("bellows.obj"),null);
    var tex = resource("bellows.png"), models = {};
    var names = ["tube","deck0","deck1","wall0","wall1","roof0","roof1"];
    for (var i = 0; i < names.length; ++i) {
        var raw = new RawModel(), name = names[i];
        for (var j = 0; j < 2; ++j) {
            var part = parts.get(name+(j ? "_inner" : "_outer")).copy();
            part.applyUVMirror(false,true);
            part.replaceAllTexture(tex);
            part.setAllRenderType(j ? "interior" : "exterior");
            raw.append(part);
        }
        models[name] = new DynamicModelHolder();
        models[name].uploadLater(raw);
    }
    return {models:models, users:0};
}
function disposeJoints(ctx,state,train) {
    if (state.usesJoints && --jointLibrary.users === 0) {
        for (var k in jointLibrary.models) jointLibrary.models[k].close();
        jointLibrary = null;
    }
    state.usesJoints = false;
}
// Coordinates match joints.py. The end rings penetrate both rubber collars,
// covering the existing pleats and landing 7 mm above the floor to avoid
// coplanar polygons on coaches with a full-length threshold.
// Geometry predating the precision pass used a generic mouth 1.246 wide.
// Retain the common sealing band when loading that legacy input.
var stockJointFit = [.657,.313];
function jointFit(car) {
    return car.fit && car.fit[0] > .64 && car.fit[1] > .26 ? car.fit : stockJointFit;
}
function jointRing(p,halfWidth) {
    var x = p.m00()*halfWidth, y = p.m01()*halfWidth, z = p.m02()*halfWidth;
    var u = p.m10(), v = p.m11(), w = p.m12();
    var i = p.m30(), j = p.m31(), k = p.m32();
    return [
        [i-x+1.007*u,j-y+1.007*v,k-z+1.007*w],
        [i+x+1.007*u,j+y+1.007*v,k+z+1.007*w],
        [i+x+3.130*u,j+y+3.130*v,k+z+3.130*w],
        [i-x+3.130*u,j-y+3.130*v,k-z+3.130*w]
    ];
}
// Use one affine basis per triangle. Even when the two end planes have
// different grades and headings, all three edges follow the real corner
// coordinates. No assumption that a twisted strip is a parallelogram.
function jointFace(ctx,m,i,model,a,b,c) {
    var x=b[0]-a[0], y=b[1]-a[1], z=b[2]-a[2];
    var u=c[0]-a[0], v=c[1]-a[1], w=c[2]-a[2];
    var nx=y*w-z*v, ny=z*u-x*w, nz=x*v-y*u;
    var length=Math.sqrt(nx*nx+ny*ny+nz*nz);
    if (length < 0.000001) return;
    m.last().asMoj().set(x,y,z,0,u,v,w,0,nx/length,ny/length,nz/length,0,a[0],a[1],a[2],1);
    ctx.drawCarModel(model,i,m);
}
function drawJoints(ctx,state,train) {
    if (!state.joints) {
        state.joints = [];
        for (var n = 0; n+1 < state.slots.length; ++n) {
            if (state.cars[state.slots[n].id].gangways[1] &&
                state.cars[state.slots[n+1].id].gangways[0]) state.joints.push(n);
        }
        if (!state.joints.length) return;
        if (jointLibrary === null) jointLibrary = acquireJoints();
        ++jointLibrary.users;
        state.usesJoints = true;
        state.jointA = new Matrices();
        state.jointB = new Matrices();
        state.jointTri = new Matrices();
    }
    if (!state.usesJoints) return;
    var world = train.lastWorldPose, left = state.jointA, right = state.jointB;
    var a = left.last().asMoj(), b = right.last().asMoj(), models = jointLibrary.models;
    var surfaces = ["deck","wall","roof","wall"];
    for (var k = 0; k < state.joints.length; ++k) {
        var i = state.joints[k], s = state.slots[i], t = state.slots[i+1];
        var fa = jointFit(state.cars[s.id]), fb = jointFit(state.cars[t.id]);
        a.identity();
        slotPose(left,train,s,i);
        left.translate(0,0,(fa[1]-s.length*.5)*s.scale);
        var regular = true, span = fa[1]*s.scale+fb[1]*t.scale;
        if (world && world[i] && world[i+1]) {
            // Copy, never mutate the renderer's world matrices. Express the
            // next socket in the local coordinates of the leading car.
            b.set(world[i].asMoj()).invertAffine().mul(world[i+1].asMoj());
            slotPose(right,train,t,i+1);
            right.translate(0,0,(t.length*.5-fb[1])*t.scale);
            var dx=b.m30()-a.m30(), dy=b.m31()-a.m31(), dz=b.m32()-a.m32();
            // Ignore the initial identity matrices and stale data at teleports.
            if (dx*dx+dy*dy+dz*dz < 16 && dz < span) {
                regular = fa[0] === fb[0] && Math.abs(dx)+Math.abs(dy)+Math.abs(dz+span) < .004 &&
                          Math.abs(a.m02()-b.m02())+Math.abs(a.m12()-b.m12()) < .0005;
            }
        }
        if (regular) {
            a.scale(fa[0]/.657,1,span);
            ctx.drawCarModel(models.tube,i,left);
        } else {
            var p = jointRing(a,fa[0]), q = jointRing(b,fb[0]);
            for (var j = 0; j < 4; ++j) {
                var h = (j+1)%4;
                jointFace(ctx,state.jointTri,i,models[surfaces[j]+"0"],p[j],p[h],q[h]);
                jointFace(ctx,state.jointTri,i,models[surfaces[j]+"1"],q[h],q[j],p[j]);
            }
        }
    }
}
