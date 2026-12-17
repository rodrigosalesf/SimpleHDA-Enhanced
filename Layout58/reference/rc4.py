"""RC4: one layout-only change, based on upstream ALC256 layouts 48/100."""
import copy
import sys
from pathlib import Path
import plistlib
from rc3 import read_layout, HEADER, FOOTER

TIMEOUT = 5000

def checked(path):
    obj = read_layout(path)
    if obj['LayoutID'] != 58 or len(obj['PathMapRef']) != 1:
        raise ValueError('Expected layout 58')
    ref = obj['PathMapRef'][0]
    if (ref['CodecID'] != [0x10ec0256] or ref['Inputs'] != ['LineIn']
        or ref['Outputs'] != ['Headphone', 'IntSpeaker']
        or 'SignalProcessing' in ref['LineIn']):
        raise ValueError('Expected RC3 topology and DSP')
    return obj

def verify(before, after):
    expected = copy.deepcopy(before)
    ref = expected['PathMapRef'][0]
    if 'IdleTimeout' in ref:
        raise ValueError('Unexpected existing timeout')
    ref['IdleTimeout'] = TIMEOUT
    if after != expected:
        raise ValueError('Only PathMapRef[0].IdleTimeout may change')

def transform(path):
    before = checked(path)
    after = copy.deepcopy(before)
    after['PathMapRef'][0]['IdleTimeout'] = TIMEOUT
    verify(before, after)
    xml = plistlib.dumps(after, sort_keys=False)
    fragment = xml[xml.index(b'<dict>'):xml.rindex(b'</dict>')+len(b'</dict>')] + b'\n'
    verify(before, plistlib.loads(HEADER + fragment + FOOTER))
    path.write_bytes(fragment)
    print('RC4: only IdleTimeout=5000 added')

if __name__ == '__main__':
    path = Path(sys.argv[1])
    if len(sys.argv) == 3 and sys.argv[2] == '--check':
        if checked(path)['PathMapRef'][0].get('IdleTimeout') != TIMEOUT:
            raise SystemExit('RC4: expected IdleTimeout=5000 not present')
        print('RC4 timeout check passed')
    elif len(sys.argv) == 3 and sys.argv[2] == '--references':
        for n in (48, 100):
            obj = read_layout(path.parent / f'layout{n}.xml')
            assert obj['LayoutID'] == n
            assert any(0x10ec0256 in r['CodecID'] and r.get('IdleTimeout') == TIMEOUT for r in obj['PathMapRef'])
        print('Pinned upstream ALC256 reference layouts verified')
    elif len(sys.argv) == 2:
        transform(path)
    else:
        raise SystemExit('Invalid arguments')
