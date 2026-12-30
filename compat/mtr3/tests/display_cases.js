// SPDX-License-Identifier: AGPL-3.0-only
// No Minecraft instance needed: cat display.js tests/display_cases.js | node
(function () {
    function expect(actual, expected) {
        if (actual !== expected) throw new Error("got "+actual+" expected "+expected);
    }
    var stop = {route:{name:"机场快线|Airport Express||internal",color:0xaa22ee,
                        lightRailRouteNumber:"S1"},
                station:{name:"虹桥|Hongqiao|ホンチャオ||private"},
                destinationName:"莘庄|Xinzhuang",
                destinationStation:{name:"终点|Terminal"}};
    var open = .1, onRoute = true;
    var train = {
        doorValue:function(){return open;},
        doorLeftOpen:[false,true,false],doorRightOpen:[false,false,false],
        isOnRoute:function(){return onRoute;},
        getThisRoutePlatforms:function(){return {size:function(){return 1;},get:function(){return stop;}};},
        getThisRoutePlatformsNextIndex:function(){return 0;}
    };
    var d = readDoorState(train,3);
    expect(matchesSignal("DOORS_OPENED_LEFT","AT_DEPOT",d,1),true);
    expect(matchesSignal("DOORS_OPENED_RIGHT","AT_DEPOT",d,1),false);
    expect(matchesSignal("DOORS_OPENED_LEFT","AT_DEPOT",d,0),false);
    expect(matchesSignal("DOORS_CLOSED_ALL","AT_DEPOT",d,0),false);
    expect(matchesSignal("DOORS_OPENED_ALL","AT_DEPOT",d,2),true);
    train.doorRightOpen[2]=true;
    d=readDoorState(train,3);
    expect(matchesSignal("DOORS_OPENED_RIGHT","AT_DEPOT",d,2),true);
    open=0;
    d=readDoorState(train,3);
    expect(matchesSignal("DOORS_CLOSED_ALL","AT_DEPOT",d,0),true);
    expect(matchesSignal("DOORS_OPENED_RIGHT","AT_DEPOT",d,2),false);
    expect(matchesSignal("AT_DEPOT","AT_DEPOT",d,2),true);
    expect(matchesSignal("ON_ROUTE_FORWARDS","AT_DEPOT",d,2),false);
    expect(ctCode({name:"上海轨道交通11号线"},0),"11");
    expect(ctCode({name:"新北捷運環狀線|Y"},0),"Y");
    expect(ctCode({name:"Line 14"},0),"14");
    expect(ctCode({name:"十三號線"},0),"13");
    expect(ctCode({name:"机场快线|Airport Express"},0),"");
    expect(ctCode({name:"虹桥2号航站楼—市区"},0),"");
    expect(ctCode({name:"1号线",lightRailRouteNumber:"L6"},0),"L6");
    expect(ctCode({name:"G1234 上海虹桥–北京南"},0),"G1234");
    var before = typeof ctKey === "undefined" ? null : ctKey;
    ctKey="sh11";
    expect(ctInformation(train,0).next,"虹桥");
    expect(ctInformation(train,1).next,"Hongqiao");
    expect(ctInformation(train,2).next,"ホンチャオ");
    expect(ctInformation(train,3).next,"虹桥");
    expect(ctInformation(train,1).destination,"Xinzhuang");
    expect(ctInformation(train,1).code,"S1");
    expect(ctInformation(train,1).color,0xaa22ee);
    stop.destinationName="\\reset";
    expect(ctInformation(train,1).destination,"Terminal");
    stop.destinationStation=null;
    expect(ctInformation(train,0).destination,"运行中");
    onRoute=false;
    expect(ctInformation(train,0).destination,"回库");
    ctKey="tp301";
    expect(ctInformation(train,0).destination,"回庫");
    ctKey=before;
})();
