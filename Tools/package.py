#!/usr/bin/env python3
#
#  package.py
#  SimpleHDA
#
#  Created by laobamac on 2026/8/27.
#  Copyright © 2026 laobamac. All rights reserved.
#
import hashlib
import json
from pathlib import Path
import plistlib
import shutil
import subprocess

root = Path(__file__).resolve().parents[1]
version = plistlib.loads((root / 'Info.plist').read_bytes())['CFBundleVersion']
dist = root / 'Dist'
dist.mkdir(exist_ok=True)
for configuration in ('Release', 'Debug'):
    subprocess.run(['python3', str(root / 'Tools/verify.py'), '--configuration', configuration], check=True)
rc = f'{version}-RC1'
reports = {}
archives = []
package = root / 'Build' / f'SimpleHDA-HAL-{version}.pkg'
if not package.is_file():
    raise SystemExit('HAL installer is missing; run zsh Tools/build.zsh')
entry = {'Arch': 'x86_64', 'BundlePath': 'SimpleHDA.kext', 'Comment': f'SimpleHDA {version}',
         'Enabled': True, 'ExecutablePath': 'Contents/MacOS/SimpleHDA',
         'MaxKernel': '', 'MinKernel': '25.0.0', 'PlistPath': 'Contents/Info.plist'}
for configuration in ('Debug', 'Release'):
    name = f'SimpleHDA-Enhanced-{rc}-{configuration.upper()}'
    stage = dist / name
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir()
    shutil.copytree(root / 'Build' / configuration / 'SimpleHDA.kext', stage / 'SimpleHDA.kext')
    shutil.copy2(package, stage / package.name)
    for filename in ('README.md', 'README.en.md', 'NOTICE.md', 'CHANGELOG.md', 'INSTALL.md', 'TEST-RESULTS.md'):
        shutil.copy2(root / filename, stage / filename)
    for filename in ('Verification.json', 'PayloadManifest.json', 'ALCManifest.json', 'ALCPatchProfile.json', 'VoodooManifest.json'):
        shutil.copy2(root / 'Build' / configuration / filename, stage / filename)
    tools = stage / 'Tools'
    tools.mkdir()
    shutil.copy2(root / 'Tools/uninstall_hal.zsh', tools / 'uninstall_hal.zsh')
    (stage / 'OpenCore-Kernel-Add.plist').write_bytes(plistlib.dumps({'Kernel': {'Add': [entry]}}))
    licenses = stage / 'Licenses'
    licenses.mkdir()
    for dependency in ('Lilu', 'xnu', 'AppleALC', 'VoodooHDA', 'MacKernelSDK'):
        for filename in ('LICENSE.txt', 'LICENSE', 'APPLE_LICENSE'):
            source = root / 'Vendor' / dependency / filename
            if source.is_file():
                shutil.copy2(source, licenses / f'{dependency}-{filename}')
    shutil.copy2(root / 'Vendor/VoodooHDA/tranc/License.h', licenses / 'VoodooHDA-ThirdParty-License.h')
    shutil.copy2(root / 'Layout58/reference/LICENSE.txt', licenses / 'Layout58-LICENSE.txt')
    shutil.copytree(root / 'Layout58', stage / 'Layout58', ignore=shutil.ignore_patterns('__pycache__'))
    files = sorted(p for p in stage.rglob('*') if p.is_file())
    hashes = {p.relative_to(stage).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    (stage / 'SHA256.json').write_text(json.dumps(hashes, ensure_ascii=False, indent=2) + '\n')
    archive = dist / f'{name}.zip'
    subprocess.run(['ditto', '-c', '-k', '--keepParent', '--norsrc', '--noextattr', str(stage), str(archive)], check=True)
    archives.append(archive)
    reports[configuration.upper()] = json.loads((stage / 'Verification.json').read_text())
    print(archive)

verification = dist / 'Verification.json'
source_sha = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
verification.write_text(json.dumps({'release': rc, 'source_sha': source_sha, 'builds': reports},
                                   sort_keys=True, indent=2) + '\n')
(dist / 'SHA256.txt').write_text(''.join(
    f'{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n'
    for path in [*archives, verification]
))
