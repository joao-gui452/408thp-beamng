"""Read BeamNG's relaxed JSON without modifying the installed game."""
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GAME_ZIP = Path(r'E:\SteamLibrary\steamapps\common\BeamNG.drive\content\vehicles\vivace.zip')

def loads(text):
    pattern = r'"(?:\\.|[^"\\])*"|//[^\r\n]*|/\*[\s\S]*?\*/|-?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?|true|false|null|[{}\[\]:,]'
    tokens = [m.group() for m in re.finditer(pattern, text) if not m.group().startswith(('//', '/*'))]
    i = 0
    def parse():
        nonlocal i
        t = tokens[i]; i += 1
        if t in ('{', '['):
            result = {} if t == '{' else []
            close = '}' if t == '{' else ']'
            while tokens[i] != close:
                if tokens[i] == ',':
                    i += 1; continue
                v = parse()
                if t == '{':
                    assert tokens[i] == ':', tokens[i:i+4]
                    i += 1
                    result[v] = parse()
                else:
                    result.append(v)
            i += 1
            return result
        if t[0] not in '\"tfn':
            return float(t) if any(c in t for c in '.eE') else int(t)
        return json.loads(t)
    result = parse()
    assert i == len(tokens), tokens[i:i+5]
    return result

def game_parts():
    result = {}
    with zipfile.ZipFile(GAME_ZIP) as z:
        for name in z.namelist():
            if name.startswith('vehicles/vivace/') and name.endswith('.jbeam') and name.count('/') == 2:
                try:
                    result.update(loads(z.read(name).decode('utf-8-sig')))
                except Exception as exc:
                    raise RuntimeError(name) from exc
    return result

if __name__ == '__main__':
    parts = game_parts()
    names = ['vivace_body','vivace_roof','vivace_hood','vivace_door_FL','vivace_door_RL','vivace_bumper_F','vivace_bumper_R','vivace_fender_L','vivace_quarterpanel_L','vivace_tailgate','vivace_glass','vivace_headlight_L','vivace_taillight_L','vivace_mirror_L']
    for n in names:
        p = parts.get(n)
        if p:
            print(json.dumps({'part':n, **{k:p[k] for k in ('slotType','slots','slots2','flexbodies') if k in p}}, ensure_ascii=False))
        else:
            print(n, 'MISSING', [k for k in parts if n.rsplit('_',1)[0] in k][:20])
