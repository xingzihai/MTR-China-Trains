// SPDX-License-Identifier: AGPL-3.0-only
// Offline exercise: name, P7 effort, brake per notch, slew, emergency, cap.
// Units m/s², m/s², m/s³, m/s², m/s. Not for operational use.
const cityProfiles={
 heritage:['经典电车',.61,.125,.46,1.22,9.8],
 tram:['低地板电车',1.09,.201,1.01,1.78,16.7],
 saddle:['跨座单轨',.98,.181,.77,1.56,20.0],
 sky:['悬挂单轨',.79,.162,.61,1.47,16.4],
 maglev:['中低速磁浮',.91,.169,.655,1.54,21.5],
 fast:['高速磁浮',.82,.147,.55,1.4,22.2],
 medium:['中运量捷运',1.06,.189,.88,1.61,20.0]
};
function practiceProfile(card){return cityProfiles[card.kind]}
