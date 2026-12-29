"""Keep the established city / route name, vehicle line and four-character speed captions."""
db={
  "khlrt": [
    "高雄 环状轻轨",
    "城轨"
  ],
  "dhlrt": [
    "新北 淡海轻轨",
    "城轨"
  ],
  "tcgreen": [
    "台中捷运 绿线",
    "地铁"
  ],
  "tpbr": [
    "台北捷运 文湖线",
    "城轨"
  ],
  "tp301": [
    "台北捷运 淡水信义线",
    "地铁"
  ],
  "tpyel": [
    "新北捷运 环状线",
    "城轨"
  ],
  "tp381": [
    "台北捷运 松山新店线",
    "地铁"
  ],
  "khred": [
    "高雄捷运 红线",
    "地铁"
  ],
  "tyloc": [
    "桃园机场捷运",
    "地铁"
  ],
  "ss4g": [
    "韶山 SS4G",
    "铁路"
  ],
  "sh11": [
    "上海 11号线",
    "地铁"
  ],
  "tyexp": [
    "桃园机场捷运",
    "地铁"
  ],
  "bj19": [
    "北京 19号线",
    "地铁"
  ],
  "c70": [
    "C70 通用敞车",
    "铁路"
  ],
  "hxd3": [
    "和谐 HXD3",
    "铁路"
  ],
  "25b": [
    "25B 绿皮慢车",
    "铁路"
  ],
  "hxd3c": [
    "和谐 HXD3C",
    "铁路"
  ],
  "sz11": [
    "深圳 11号线",
    "地铁"
  ],
  "hxd2": [
    "和谐 HXD2",
    "铁路"
  ],
  "hxd1": [
    "和谐 HXD1",
    "铁路"
  ],
  "25g": [
    "25G 绿皮客车",
    "铁路"
  ],
  "gq70": [
    "GQ70 轻油罐车",
    "铁路"
  ],
  "p70": [
    "P70 通用棚车",
    "铁路"
  ],
  "hxd1c": [
    "和谐 HXD1C",
    "铁路"
  ],
  "emu800": [
    "台铁 EMU800",
    "铁路"
  ],
  "gz3": [
    "广州 3号线",
    "地铁"
  ],
  "emu900": [
    "台铁 EMU900",
    "铁路"
  ],
  "dg2": [
    "东莞 2号线",
    "地铁"
  ],
  "temu1000": [
    "台铁 太鲁阁号",
    "铁路"
  ],
  "wzs1": [
    "温州 S1线",
    "地铁"
  ],
  "temu2000": [
    "台铁 普悠玛号",
    "铁路"
  ],
  "hz19": [
    "杭州 19号线",
    "地铁"
  ],
  "emu3000": [
    "台铁 新自强号",
    "铁路"
  ],
  "25k": [
    "25K 快速客车",
    "铁路"
  ],
  "cd18": [
    "成都 18号线",
    "地铁"
  ],
  "df4d": [
    "东风 DF4D",
    "铁路"
  ],
  "hxd1d": [
    "和谐 HXD1D",
    "铁路"
  ],
  "df11": [
    "东风 DF11",
    "铁路"
  ],
  "df11g": [
    "东风 DF11G",
    "铁路"
  ],
  "crh6a": [
    "和谐号 CRH6A",
    "铁路"
  ],
  "crh1a": [
    "和谐号 CRH1A",
    "铁路"
  ]
}
def wordmark(k,text):
 section=db[k][1]
 if section=='铁路':
  return text.replace(' ','  ')
 if section=='地铁':
  if '机场捷运' in text:return text
  city,route=text.split(' ',1)
  network=db[k][0].split(' ')[0]
  if network==city:network+='地铁'
  return network+'  '+route
 return text
def basis(t):
 return {'最高运营':'运营上限','最高运行':'运行上限','车辆最高':'车辆上限','机车最高':'机车上限'}.get(t,t)
