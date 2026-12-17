# RC4 — final qualification (no new kernel behavior)

RC4 ends this development cycle. The RC3 binary remains the experimental candidate; RC2 remains the fallback. No EAPD or D0/D3 overrides, no changes to TGLDmic, WhateverXe, ACPI or EFI are introduced.

## Observed package power

| Run | Samples | Mean W | Median W | Package C2 |
|---|---:|---:|---:|---:|
| Layout 56 | 60 | 13.1275 | 13.36 | 0% |
| RC2 idle on battery | 60 | 5.9005 | 5.73 | 85.9488% |
| RC3 initial | 60 | 5.8512 | 5.57 | 64.2030% |
| RC3 extended | 180 | 5.9855 | 5.46 | 78.0417% |

These are model-derived CPU+GT+SA power, not whole-system battery discharge. Unequal workloads and durations prevent causal attribution.

## Final gate

Use scripts/battery.py RC3 and RC2 with the same 180-second duration, battery-only power, equal brightness, same background applications, and equal post-boot settling time. The sampler reads battery-reported voltage and instantaneous discharge current every five seconds. It aborts on invalid data or external power. Confirm audio output, volume, internal mic, analog input if used, and absence of interruptions. Prefer RC2 if RC3 does not provide a clear repeatable advantage or has audio regressions. Treat differences near measurement noise as inconclusive; do not claim battery-life gain without supporting measurements.

No further revision is planned. RC4 is a qualification milestone, not a newly modified kext.
