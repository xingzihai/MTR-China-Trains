"""One native MTR next-station sign with two directions, attached to the OBJ car.

The OBJ mesh holds the black fascia. The Blockbench file supplies the two
font drawing surfaces to BlockbenchModelLoader through MTR's DISPLAY type.
"""
import json
from PIL import Image


def write_displays(base):
    """Build the shared interior sign. Return its MTR model and relative files."""
    base.mkdir(parents=True, exist_ok=True)
    prefix = 'mtr:cnmetro/'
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
    poses = {'positionDefinitions': [{'name': 'both', 'positions': [{}], 'positionsFlipped': [{}]}]}
    properties = {'modelYOffset': 0, 'parts': [
        {'names': [group], 'positionDefinitions': ['both'], 'type': 'DISPLAY',
         'displayType': 'NEXT_STATION', 'displayOptions': ['CYCLE_LANGUAGES'],
         'displayColor': 'FFC657', 'displayColorCjk': 'FFC657',
         'displayMaxLineHeight': 2.7, 'displayCjkSizeRatio': 1,
         'displayXPadding': 0, 'displayYPadding': 0, 'displayDefaultText': '暂停服务|Not in service'}
    ]}
    files = {'led.bbmodel': bb, 'led.json': properties, 'led_pos.json': poses}
    for name, data in files.items():
        (base / name).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
    Image.new('RGB', (32, 8), '#10191d').save(base / 'led.png')
    return ({
        'modelResource': prefix+'led.bbmodel', 'textureResource': prefix+'led.png',
        'modelPropertiesResource': prefix+'led.json', 'positionDefinitionsResource': prefix+'led_pos.json'
    }, list(files)+['led.png'])
