"""Replay the Acer RC4 in staging, keeping the pinned AppleALC checkout clean."""
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / 'Vendor/AppleALC/Resources'
OVERLAY = ROOT / 'Generated/Layout58'
REFERENCE = ROOT / 'Layout58/reference'
CODEC = 0x10ec0256
INFO = Path('ALC256/Info.plist')
PINS = Path('PinConfigs.kext/Contents/Info.plist')
LAYOUT = INFO.with_name('layout58.xml')
PLATFORMS = INFO.with_name('Platforms58.xml')
FILES = (INFO, PINS, LAYOUT, PLATFORMS)
SPEAKER_WAKE = bytes.fromhex('01470c02')
# SET_EAPD_BTLENABLE on the Layout 58 headphone pin (0x21).
HEADPHONE_WAKE = bytes.fromhex('02170c02')


def resource(path):
    return OVERLAY / path if path in FILES else UPSTREAM / path


def load(path):
    return plistlib.loads(path.read_bytes())


def pin_defaults(path):
    return load(path)['IOKitPersonalities']['as.vit9696.AppleALC']['HDAConfigDefault']


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def headset_pin(entries):
    matching = [item for item in entries if (item['CodecID'], item['LayoutID']) == (CODEC, 58)]
    require(len(matching) == 1, 'Expected exactly one ALC256 Layout 58 PinConfig')
    return matching[0]


def apply_headphone_wake(path):
    document = load(path)
    entries = document['IOKitPersonalities']['as.vit9696.AppleALC']['HDAConfigDefault']
    pin = headset_pin(entries)
    require(pin['WakeConfigData'] == SPEAKER_WAKE and pin['WakeVerbReinit'] is True,
            'Expected the unmodified RC4 wake sequence')
    pin['WakeConfigData'] += HEADPHONE_WAKE
    path.write_bytes(plistlib.dumps(document, sort_keys=False))


def verify_overlay(resources):
    baseline = load(UPSTREAM / INFO)
    current = load(resources / INFO)
    require(current['CodecID'] == CODEC & 0xffff and current['Vendor'] == 'Realtek',
            'Layout 58 must be registered for Realtek ALC256')
    for kind, path in (('Layouts', LAYOUT), ('Platforms', PLATFORMS)):
        entries = current['Files'][kind]
        custom = [item for item in entries if item['Id'] == 58]
        require(len(custom) == 1 and custom[0]['Path'] == path.name + '.zlib'
                and not custom[0].get('MinKernel') and not custom[0].get('MaxKernel'),
                f'Unexpected Layout 58 {kind} mapping')
        entries.remove(custom[0])
    require(current == baseline, 'RC4 modified pre-existing ALC256 metadata or mappings')

    original = pin_defaults(UPSTREAM / PINS)
    new = load(resources / PINS)
    entries = new['IOKitPersonalities']['as.vit9696.AppleALC']['HDAConfigDefault']
    require(len(original) == 663 and len(entries) == 664,
            'Expected exactly one PinConfig appended to the baseline')
    pin = headset_pin(entries)
    require(pin['FuncGroup'] == 1 and bool(pin['ConfigData']) and len(pin['ConfigData']) % 4 == 0
            and pin['WakeConfigData'] == SPEAKER_WAKE + HEADPHONE_WAKE and pin['WakeVerbReinit'] is True,
            'Unexpected Layout 58 pin or wake verbs')
    entries.remove(pin)
    require(new == load(UPSTREAM / PINS), 'RC4 modified pre-existing PinConfigs')
    return pin


def prepare():
    with TemporaryDirectory(prefix='simplehda-layout58-') as work:
        work = Path(work)
        resources = work / 'Resources'
        for path in (INFO, PINS, INFO.with_name('layout48.xml'), INFO.with_name('layout100.xml')):
            target = resources / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(UPSTREAM / path, target)
        patch = REFERENCE / 'ALC256-Acer-Layout58-RC2.patch'
        subprocess.run(['git', 'apply', '--whitespace=error', str(patch)], cwd=work, check=True)
        preserved = {path: (resources / path).read_bytes() for path in (INFO, PINS, PLATFORMS)}
        layout = resources / LAYOUT
        for script, options in (('rc3.py', ()), ('rc4.py', ('--references',)),
                                ('rc4.py', ()), ('rc4.py', ('--check',)), ('rc3.py', ('--check',))):
            subprocess.run([sys.executable, str(REFERENCE / script), str(layout), *options], check=True)
        require(all((resources / path).read_bytes() == raw for path, raw in preserved.items()),
                'RC3/RC4 unexpectedly modified RC2 files other than the layout')
        apply_headphone_wake(resources / PINS)
        verify_overlay(resources)
        subprocess.run(['plutil', '-lint', *[str(resources / path) for path in FILES]], check=True)
        for path in FILES:
            target = OVERLAY / path
            target.parent.mkdir(parents=True, exist_ok=True)
            data = (resources / path).read_bytes()
            if not target.exists() or target.read_bytes() != data:
                target.write_bytes(data)


if __name__ == '__main__':
    prepare()
