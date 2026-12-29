// SPDX-License-Identifier: AGPL-3.0-only
// Offline exercise: name, P7 effort, brake per notch, slew, emergency, cap.
// Units m/s², m/s², m/s³, m/s², m/s. Not for operational use.
function practiceProfile(card){
 if(card.category==='货车'||['hxd1','hxd2','hxd1c','hxd3','ss4g','df8b','df4b'].includes(card.key))
  return ['货运机车',.345,.096,.318,1.07,15.5];
 if(card.kind==='emu'){
  if(['crh6a','emu900','emu800'].includes(card.key))return ['城际动车组',.95,.167,.773,1.58,22];
  if(card.key==='cr200j')return ['动力集中动车组',.48,.124,.525,1.3,21];
  return ['动车组',.665,.14,.632,1.41,22.2];
 }
 return ['客运机车',.48,.121,.52,1.24,17.5];
}
