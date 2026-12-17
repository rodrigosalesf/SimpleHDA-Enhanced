import copy
import plistlib
import sys
from pathlib import Path

HEADER = b'<?xml version="1.0"?><plist version="1.0">'
FOOTER = b'</plist>'
EXPECTED = ['DspNoiseReduction', 'DspEqualization32', 'DspGainStage', 'DspClientGainAdjustStage']


def read_layout(path):
    raw = path.read_bytes()
    if not raw.startswith(b'<dict>'):
        raise ValueError('Unexpected layout XML format')
    return plistlib.loads(HEADER + raw + FOOTER)


def verify(before, after):
    expected = copy.deepcopy(before)
    del expected['PathMapRef'][0]['LineIn']['SignalProcessing']
    if after != expected:
        raise ValueError('RC3 must remove only LineIn.SignalProcessing')


def transform(path):
    before = read_layout(path)
    refs = before['PathMapRef']
    if before['LayoutID'] != 58 or len(refs) != 1:
        raise ValueError('Expected RC2 layout 58')
    ref = refs[0]
    if ref['CodecID'] != [0x10ec0256] or ref['Inputs'] != ['LineIn'] or ref['Outputs'] != ['Headphone', 'IntSpeaker']:
        raise ValueError('Unexpected RC2 route configuration')
    sp = ref['LineIn']['SignalProcessing']
    if set(sp) != {'SoftwareDSP'}:
        raise ValueError('Unexpected signal processing structure')
    dsp = sp['SoftwareDSP']
    if set(dsp) != {f'DspFunction{i}' for i in range(4)} or [dsp[f'DspFunction{i}']['FunctionInfo']['DspFuncName'] for i in range(4)] != EXPECTED:
        raise ValueError('Unexpected RC2 DSP chain')
    after = copy.deepcopy(before)
    del after['PathMapRef'][0]['LineIn']['SignalProcessing']
    verify(before, after)
    xml = plistlib.dumps(after, sort_keys=False)
    fragment = xml[xml.index(b'<dict>'):xml.rindex(b'</dict>') + len(b'</dict>')] + b'\n'
    verify(before, plistlib.loads(HEADER + fragment + FOOTER))
    path.write_bytes(fragment)
    print('RC3 verified: only LineIn.SignalProcessing removed')


if __name__ == '__main__':
    path = Path(sys.argv[1])
    if len(sys.argv) == 3 and sys.argv[2] == '--check':
        if 'SignalProcessing' in read_layout(path)['PathMapRef'][0]['LineIn']:
            raise SystemExit('RC3 regression test failed: inherited DSP remains')
        print('RC3 regression test passed')
    else:
        transform(path)
