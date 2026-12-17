# Validação da SimpleHDA-Enhanced 1.0.3 RC2

## Verificação automatizada

Consulte a conclusão do workflow e o `Verification.json` da execução correspondente. Os relatórios registram o SHA do código, arquitetura, hashes, perfis, mapeamentos e PinConfigs por configuração. Os valores esperados são 110 perfis, 1.408 mapeamentos e 664 PinConfigs. O build roda as verificações originais da SimpleHDA e checa se os recursos RC4 gerados e a base de pinos aparecem no executável final. A seleção nativa padrão e a opção VoodooHDA seguem o código da v1.0.3.

## Roteiro no Acer

Status físico desta RC2: pendente. Na RC1, o usuário confirmou os alto-falantes, o fone P2, o microfone do headset e o TGLDmic. Depois do repouso, o fone apresentou chiado que persistiu ao recolocar o plugue. Teste com a EFI USB no Tahoe 25G342. Anote a variante da build e as versões do OpenCore, Lilu, TGLDmic e WhateverXe.

1. Após o boot, confira `SimpleHDAALCProvider=embedded`, `SimpleHDABackend=native`, layout 58 por `shdaid`, `SimpleHDALayoutApplied=58`, `SimpleHDAPlatformApplied=58` e `SimpleHDAControllerStarted`. Registre `SimpleHDAState` e `SimpleHDADetail`, além de confirmar a ausência de AppleALC externa carregada.
2. Reproduza áudio nos alto-falantes internos, percorra o controle de volume e deixe tocar por pelo menos 30 minutos. Registre chiados, cortes e desequilíbrio.
3. Conecte o headset TRRS com áudio tocando. Confirme detecção, saída no fone e retorno aos alto-falantes após desconectar. Selecione a entrada analógica e grave uma amostra para confirmar a origem.
4. Desconecte o headset. Selecione o microfone interno do TGLDmic e grave outra amostra. Teste Siri manual e Ditado com essa entrada.
5. Faça três ciclos de repouso e wake com o headset conectado e três com ele desconectado. Ouça o fone antes de recolocar o plugue em cada ciclo com o headset. Repita reprodução, detecção e gravação após cada retorno. Teste reativação depois de pausas de 5 e 30 segundos e confirme funcionamento após três reinicializações.

```sh
kmutil showloaded | grep -Ei 'SimpleHDA|AppleALC|TGLDmic|Lilu|WhateverXe'
ioreg -lw0 | grep -Ei 'SimpleHDA|alc-layout-id|layout-id'
system_profiler SPAudioDataType
sudo powermetrics --samplers cpu_power -i 1000 -n 60
```

Confirme reprodução e captura audíveis. As propriedades do IORegistry descrevem o estado do driver.

## Energia

Compare a AppleALC RC4 externa com a SimpleHDA-Enhanced RC2, repetindo em ordem alternada e com o mesmo HAL, brilho, nível de bateria, carga de aplicativos e tempo de estabilização. Registre janelas de idle, pós-reprodução, pós-desconexão e pós-wake. Compare o microfone digital ocioso e em captura, pois o TGLDmic pode manter o controlador ativo enquanto grava. Use `powermetrics` para estimativas do package Intel e `Layout58/reference/battery.py` para descarga da bateria. Registre distribuição, contagem de leituras distintas e temperatura.

A diferença histórica RC3 → RC4 externa foi de 14,705 W para 14,339 W (−2,49%) em condições parcialmente diferentes. Os dados históricos estão em Layout58/reference/TESTS.md. A economia causal da arquitetura integrada e o efeito em runtime de `IdleTimeout=5000` permanecem sem medição. Os próximos diagnósticos são a residência dos estados de energia do controlador e codec, a latência de reativação, os eventos de wake e a atividade concomitante do TGLDmic. Use essas medições para decidir se alguma mudança de energia é justificada.
