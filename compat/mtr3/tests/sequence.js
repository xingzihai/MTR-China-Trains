// SPDX-License-Identifier: AGPL-3.0-only
// Run with: node compat/mtr3/tests/sequence.js PACK.zip
const fs = require("node:fs"), child = require("node:child_process"), assert = require("node:assert/strict");
const source = fs.readFileSync(__dirname+"/../train.js","utf8");
const {sequence,doorStroke} = Function(source+"\nreturn {sequence,doorStroke};")();
const plans = JSON.parse(child.execFileSync("python3",["-c",[
    "import json,sys,zipfile",
    "z=zipfile.ZipFile(sys.argv[1])",
    "print(json.dumps({k.split('/')[-1][:-5]:json.loads(z.read(k)) for k in z.namelist() if k.startswith('assets/mtr/ct3/trains/') and k.endswith('.json')}))"
].join("\n"),process.argv[2]],{encoding:"utf8"}));
const power = /_(?:panto|pan(?:_vip|_link|_row)?|sleep_up)$/;
let checked=0, powered=0, worst=0, worstEnds=0, infill=0;
for (const [key,p] of Object.entries(plans)) {
    const n=p.cars.length;
    for (let count=1;count<=20;count++) {
        const slots=sequence(p,count), ids=slots.map(s=>s.id);
        assert.equal(ids.length,count,key);
        assert.equal(ids[0],p.cars[0],key);
        if (count===n) {
            assert.deepEqual(ids,p.cars,key);
            worst=Math.max(worst,Math.abs(slots[0].scale-1));
            assert.ok(Math.abs(slots[0].scale-1)<.05,key);
        }
        if (count>1 && !(count===2 && p.cars[1]===p.cars[0]+"_b"))
            assert.equal(ids[count-1],p.cars[n-1],key);
        if (count>1 && p.cars[1]===p.cars[0]+"_b") {
            assert.equal(ids[1],p.cars[1],key);
            assert.equal(ids.filter(id=>id===p.cars[1]).length,1,key);
        }
        if (count>=3 && p.cars.some(id=>power.test(id))) {
            assert.ok(ids.some(id=>power.test(id)),key);
            powered++;
        }
        if (n===2 && count>2) {
            for (let j=1;j<count;j++) assert.notEqual(ids[j-1],ids[j],key);
            if (count%2) {assert.equal(ids[count-2],p.infill,key);infill++;}
        }
        let prev;
        for (let j=0;j<count;j++) {
            const s=slots[j], center=(j+.5)*p.pitch-s.offset;
            const front=center-s.scale*s.length/2;
            if (j) assert.ok(Math.abs(prev-front)<1e-8,key+" gap");
            else worstEnds=Math.max(worstEnds,Math.abs(front));
            prev=center+s.scale*s.length/2;
        }
        worstEnds=Math.max(worstEnds,Math.abs(prev-count*p.pitch));
        checked++;
    }
}
assert.ok(worstEnds<=.475000001);
for (let p=0;p<=1;p+=.01) {
    const a=doorStroke("STANDARD",p), b=doorStroke("PLUG_FAST",p), c=doorStroke("PLUG_SLOW_2",p);
    assert.ok(a.out===0 && a.bias===0 && b.out===c.out && b.slide>=c.slide);
}
console.log({plans:Object.keys(plans).length,checked,powered,infill,worst,worstEnds});
