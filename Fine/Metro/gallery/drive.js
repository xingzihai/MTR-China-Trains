// SPDX-License-Identifier: AGPL-3.0-only
// Offline exercise: name, P7 effort, brake per notch, slew, emergency, cap.
// Units m/s², m/s², m/s³, m/s², m/s. Not for operational use.
function practiceProfile(card){
 if(card.train==='D')return ['快线地铁',.9,.169,.79,1.55,22];
 if(card.train==='L')return ['直线电机地铁',1.08,.193,.872,1.69,20];
 if(['A','As','高运量'].includes(card.train))return ['大运量地铁',1.06,.18,.86,1.65,20];
 if(card.key==='tyexp')return ['机场直达车',.96,.17,.71,1.51,21.5];
 return ['地铁',1.14,.185,.92,1.68,20];
}
