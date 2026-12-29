"""One native MTR next-station sign with two directions, attached to the OBJ car.

The OBJ mesh holds the black fascia. The Blockbench file supplies the two
font drawing surfaces to BlockbenchModelLoader through MTR's DISPLAY type.
"""
import json
from copy import deepcopy
from PIL import Image


def template():
    """A single field for the sign builders, with a stable object UUID."""
    group = 'led_station'
    part = 'de185c53-e23b-43bf-a0bc-f3ca4692aa77'
    # Blockbench modded-entity coordinates are sixteenths of a metre.
    # The same element is instantiated with a half turn on the opposite side.
    plane = {
        'name': 'display', 'type': 'cube', 'uuid': part, 'box_uv': True,
        'from': [-7, 46.5, -1], 'to': [7, 49.5, -1],
        'origin': [0, 0, 0], 'uv_offset': [0, 0],
        'faces': {f: {'uv': [0, 0, 14, 3], 'texture': 0} for f in ('north', 'south')}
    }
    bb = {
        'meta': {'format_version': '4.10', 'model_format': 'modded_entity', 'box_uv': True},
        'name': 'Next station', 'resolution': {'width': 32, 'height': 8},
        'elements': [plane],
        'outliner': [{'name': group, 'uuid': 'fea0d51f-2026-4ff8-83e4-24916221ce17',
                      'origin': [0, 0, 0], 'children': [part]}]
    }
    properties = {'modelYOffset': 0, 'parts': [
        {'names': [group], 'positionDefinitions': ['both'], 'type': 'DISPLAY',
         'displayType': 'NEXT_STATION', 'displayOptions': ['CYCLE_LANGUAGES'],
         'displayColor': 'FFC657', 'displayColorCjk': 'FFC657',
         'displayMaxLineHeight': 2.7, 'displayCjkSizeRatio': 1,
         'displayXPadding': 0, 'displayYPadding': 0, 'displayDefaultText': '暂停服务|Not in service'}
    ]}
    return bb,properties


def write_displays(base,namespace='cnmetro'):
    """Two sides of the next-stop board each include a live line colour."""
    base.mkdir(parents=True, exist_ok=True)
    prefix = 'mtr:'+namespace+'/'
    poses = {'positionDefinitions': [{'name': 'both', 'positions': [{}], 'positionsFlipped': [{}]}]}
    bb,properties=template()
    # Right inset. Two full pixel units in the Blockbench display surface.
    marker=deepcopy(bb['elements'][0])
    marker.update({'from':[-9.375,47.25,-1],'to':[-7.375,49.25,-1],
                   'uuid':'4009c1b3-4648-45d0-a6ce-29c978cbb734'})
    for f in marker['faces'].values():f['uv']=[0,0,2,2]
    bb['elements'].append(marker)
    bb['outliner'].append(dict(name='line_colour',origin=[0,0,0],
                          children=[marker['uuid']],uuid='afd54d09-e233-4f19-a838-e8b084431ad6'))
    properties['parts'].append(dict(properties['parts'][0],names=['line_colour'],
                         displayType='ROUTE_COLOR_ROUNDED',displayOptions=[],displayDefaultText=''))
    files = {'led.bbmodel': bb, 'led.json': properties, 'led_pos.json': poses}
    for name, data in files.items():
        (base / name).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
    Image.new('RGB', (32, 8), '#10191d').save(base / 'led.png')
    return ({
        'modelResource': prefix+'led.bbmodel', 'textureResource': prefix+'led.png',
        'modelPropertiesResource': prefix+'led.json', 'positionDefinitionsResource': prefix+'led_pos.json'
    }, list(files)+['led.png'])


def add_terminal(base,stem,m,rev,spec,paths):
    """Same physical display across the fleet, in each cab's own coordinates.

    Only the 3D-backed apertures are recorded on the mesh. The position
    definitions are separate for each MTR vehicle (also for mirrored cars).
    """
    from . import platform,frontled
    frontled.add(base,stem,m,rev,spec,paths)
    platform.add(base,stem,m,rev,spec,paths)
    if not m.terminals:return
    small=m.compact_screen
    w,h=(6,1) if small else (8,2)
    base_name='cab_compact' if small else 'cab_terminal'
    prefix='mtr:'+base.name+'/'
    name=base_name+'.bbmodel'
    props=base_name+'.json'
    pos=stem+'_terminal_pos.json'
    if name not in paths:
        bb,data=template()
        bb['name']='Cab destination'
        bb['elements'][0].update({'from':[-w/2,-h/2,0],'to':[w/2,h/2,0]})
        for f in bb['elements'][0]['faces'].values():f['uv']=[0,0,w,h]
        bb['outliner'][0]['name']=base_name
        data['parts'][0].update(names=[base_name],positionDefinitions=['mount'],
                                displayType='DESTINATION',displayMaxLineHeight=.89 if small else 1.72,
                                displayColor='A9F2E0',displayColorCjk='A9F2E0',
                                displayDefaultText='待命|Standby')
        # One shared anchor, two independent native display fields.
        el=deepcopy(bb['elements'][0])
        el.update({'from':[-w/2,h*.5+.25,0],'to':[w/2,h*1.5+.25,0],
                   'uuid':'c8212cc6-1b5a-41bd-b4cb-2c24719d6491'})
        bb['elements'].append(el)
        second=deepcopy(bb['outliner'][0])
        second.update(name='cab_station',children=[el['uuid']],uuid='e0ad23ec-d3f0-4936-b105-78b5e00e9f52')
        bb['outliner'].append(second)
        data['parts'].append(dict(data['parts'][0],names=['cab_station'],displayType='NEXT_STATION',
                                  displayColor='FFD481',displayColorCjk='FFD481',
                                  displayDefaultText='—'))
        for file,res in ((name,bb),(props,data)):
            (base/file).write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        paths.update((name,props))
    mount=dict(name='mount',positions=[],positionsFlipped=[])
    for x,y,z,s in m.terminals:
        if rev:x,z,s=-x,-z,-s
        # ModelPropertiesPart negates position-X only for positionsFlipped,
        # and its display transformation negates the Y and Z offsets.
        mount['positionsFlipped' if s<0 else 'positions'].append(
            {'x':round(16*x*s,6),'y':round(-16*y,6),'z':round(-16*z,6)})
    (base/pos).write_text(json.dumps(dict(positionDefinitions=[mount]),indent=2)+'\n',encoding='utf8')
    paths.add(pos)
    spec['models'].append(dict(modelResource=prefix+name,textureResource=prefix+'led.png',
                          modelPropertiesResource=prefix+props,positionDefinitionsResource=prefix+pos))
