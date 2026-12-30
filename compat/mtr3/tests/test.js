var train={trainCars:function(){return NN},doorLeftOpen:[],doorRightOpen:[],isOnRoute:function(){return true},isReversed:function(){return false},doorValue:function(){return 1},getThisRoutePlatformsNextIndex:function(){return 0},getThisRoutePlatforms:function(){return {size:function(){return 1},get:function(){return {route:{name:"11号线",color:0x992200},station:{name:"人民广场"},destinationName:"测试站"}}}}};
for(var i=0;i<NN;i++){train.doorLeftOpen.push(true);train.doorRightOpen.push(false);}
var state={};create(ctx,state,train);render(ctx,state,train);
train.isReversed=function(){return true};train.doorValue=function(){return 0};render(ctx,state,train);
train.isOnRoute=function(){return false};state.tick=0;train.doorValue=function(){return .3};
for(var i=0;i<NN;i++){train.doorLeftOpen[i]=false;train.doorRightOpen[i]=true;}
render(ctx,state,train);dispose(ctx,state,train);
if(Object.keys(shared).length!==0)throw new Error("leak");
