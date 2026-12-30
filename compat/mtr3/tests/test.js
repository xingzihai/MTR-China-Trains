// SPDX-License-Identifier: AGPL-3.0-only
// Synthetic routes, door masks and staggered poses on the real Rhino + NTE loaders.
var testPlan = readPlan("trains/"+ctKey);
function exercise(count) {
    var train = {
        trainCars:function(){return count;},doorLeftOpen:[],doorRightOpen:[],
        isOnRoute:function(){return true;},isReversed:function(){return false;},
        doorValue:function(){return 1;},isClientPlayerRiding:function(){return true;},
        speed:function(){return 1.5;},isCurrentlyManual:function(){return true;},
        getThisRoutePlatformsNextIndex:function(){return 0;},
        getThisRoutePlatforms:function(){return {
            size:function(){return 1;},
            get:function(){return {route:{name:"十一号线|Line 11",color:0x992200,lightRailRouteNumber:"11"},
                station:{name:"人民广场|People's Square"},destinationName:"测试站|Test"};}
        };}
    };
    for (var i=0;i<count;i++){train.doorLeftOpen.push(true);train.doorRightOpen.push(false);}
    var state={};
    create(ctx,state,train);
    render(ctx,state,train);
    if (state.dial && state.dialText !== "108 MAN") throw new Error("speed display");
    train.isReversed=function(){return true;};
    train.doorValue=function(){return 0;};
    train.lastWorldPose=[];
    train.lastCarRotation=[];
    for (i=0;i<count;i++){
        var m=new Matrices(), angle=.01*i;
        m.translate(0,0,-testPlan.pitch*i);
        m.rotateY(angle);
        train.lastWorldPose.push(m.last());
        train.lastCarRotation.push(new Vector3f(0,angle,0));
    }
    render(ctx,state,train);
    train.isOnRoute=function(){return false;};
    state.tick=0;
    train.doorValue=function(){return .3;};
    for (i=0;i<count;i++){train.doorLeftOpen[i]=false;train.doorRightOpen[i]=i===1;}
    var doors=readDoorState(train,count);
    if (matchesSignal("DOORS_OPENED_ALL","AT_DEPOT",doors,0) !== (count>1)) throw new Error("interlock");
    if (count>1 && matchesSignal("DOORS_OPENED_LEFT","AT_DEPOT",doors,1)) throw new Error("side");
    render(ctx,state,train);
    dispose(ctx,state,train);
    if(Object.keys(shared).length!==0 || jointLibrary!==null)throw new Error("leak");
}
exercise(NN);
