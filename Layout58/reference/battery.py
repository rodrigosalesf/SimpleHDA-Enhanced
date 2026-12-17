#!/usr/bin/env python3
"""Read-only battery discharge sampler; current in mA, voltage in mV."""
import argparse
import json
import plistlib
import statistics
import subprocess
import time


def watts(b):
    if b.get('ExternalConnected') is not False or b.get('IsCharging') is not False:
        raise ValueError('Battery-only operation not confirmed')
    v, a = b.get('Voltage'), b.get('InstantAmperage')
    if type(v) is not int or type(a) is not int or not 5000 <= v <= 25000:
        raise ValueError('Missing or invalid voltage/current')
    for bits in (32, 64):
        if 2**bits-30000 <= a < 2**bits:
            a -= 2**bits
            break
    if not -30000 <= a < 0:
        raise ValueError('Discharge current missing or invalid')
    return -v*a/1_000_000


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('label', choices=['RC2','RC3','RC4'])
    p.add_argument('--seconds', type=int, default=180)
    args = p.parse_args()
    if args.seconds < 30 or args.seconds % 5:
        p.error('seconds must be a multiple of 5 and at least 30')
    rows = []
    start = time.monotonic()
    for i in range(args.seconds//5):
        time.sleep(max(0,start+5*(i+1)-time.monotonic()))
        try:
            raw = subprocess.check_output(['/usr/sbin/ioreg','-a','-r','-c','AppleSmartBattery'], timeout=4)
            nodes = plistlib.loads(raw)
            if len(nodes) != 1:
                raise ValueError('Expected one battery')
            b = nodes[0]
            rows.append(dict(seconds=round(time.monotonic()-start,2), watts=watts(b), voltage_mV=b['Voltage'], current_raw=b['InstantAmperage']))
        except (ValueError, OSError, subprocess.SubprocessError) as e:
            p.exit(1, f'Measurement aborted: {e}\n')
    values = [r['watts'] for r in rows]
    print(json.dumps(dict(label=args.label, samples=len(rows), mean_W=statistics.mean(values), median_W=statistics.median(values), min_W=min(values), max_W=max(values), readings=rows), indent=2))


if __name__ == '__main__':
    main()
