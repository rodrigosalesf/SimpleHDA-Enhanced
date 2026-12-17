# Validation / Validação — 2026-12-10

Single Acer Aspire 5 A515-57, i5-12450H, ALC256, Tahoe 25G342. Aggregated observations; no raw personal logs or device identifiers.

| Revision | Change | CI |
| --- | --- | --- |
| RC2 | Layout 58, separate AppleHDA DMIC route | [Build](https://github.com/rodrigosalesf/Acer-Aspire-5-A515-57-AppleALC/actions/runs/48565494417) |
| RC3 | Remove only LineIn.SignalProcessing (four inherited DSP stages) | [Build](https://github.com/rodrigosalesf/Acer-Aspire-5-A515-57-AppleALC/actions/runs/48572105424) |
| RC4 | Add only PathMapRef[0].IdleTimeout=5000, based on upstream layouts 48 and 100 | [Build](https://github.com/rodrigosalesf/Acer-Aspire-5-A515-57-AppleALC/actions/runs/48584149046) |

RC4 CI passed reference checks, negative/positive timeout checks, RC3 regression checks, Platforms58 and PinConfigs preservation, plist validation, Lilu and AppleALC compilation, x86_64 verification and SHA256 generation. Structural checks do not prove runtime compatibility.

## Package Intel — powermetrics

| Observation | Samples | Mean W | Median W | Package C2 |
| --- | ---: | ---: | ---: | ---: |
| Layout 56 (different load) | 60 | 13.13 | 13.36 | 0% |
| RC2 initial | 60 | 8.33 | 9.63 | 33.25% |
| RC2 YouTube music | 60 | 7.23 | 6.10 | 45.78% |
| RC2 battery idle | 60 | 5.90 | 5.73 | 85.95% |
| RC3 initial | 60 | 5.85 | 5.57 | 64.20% |
| RC3 extended | 180 | 5.99 | 5.46 | 78.04% |

Model-derived CPU+GT+SA estimates, not full-system power. Different load and duration prevent causal comparisons. Command: `sudo powermetrics --samplers cpu_power -i 1000 -n 60` (180 for extended run).

## Battery / Bateria

`python3 scripts/battery.py RC3 --seconds 180` / RC4. Poll battery voltage and negative current every five seconds; 36 polls, four distinct values per run.

| Battery discharge / Descarga (180 s) | RC3 | RC4 |
| --- | ---: | ---: |
| Mean / Média | 14.705 W | 14.339 W |
| Median / Mediana | 14.092 W | 13.915 W |
| Minimum / Mínimo | 13.771 W | 13.795 W |
| Maximum / Máximo | 18.707 W | 16.062 W |

Observed difference: -0.366235 W (-2.49%). Different battery voltages and slow telemetry limit the comparison; no causal IdleTimeout benefit or guaranteed battery-life increase established. Target 12–13 W not reached.

## Functional / Funcional

Maintainer reported working audio and Combo Jack in RC3/RC4, confirmed everything OK before internal EFI migration. Internal boot log showed AppleALC 1.9.9 loaded and alc-layout-id 3a000000; no revision-specific runtime marker. Digital microphone uses separate TGLDmic. No independent headset-input trace, HDMI or sleep/wake qualification. Restore RC3 or EFI backup if regression occurs.

## Resumo em português

Compilação e verificações estruturais aprovadas. Descarga média de 14,71 W na RC3 e 14,34 W na RC4, redução observada de 2,49%, sem comprovação causal. Os testes de potência do package Intel não representam consumo total do notebook; diferentes cargas limitam comparações. Áudio e Combo Jack relatados como funcionais, layout 58 ativo após instalação na EFI interna. Testado em um único equipamento; não há garantia de compatibilidade universal. Nenhuma RC5 planejada.
