# SimpleHDA-Enhanced 1.0.3 RC2

- Candidata para o chiado no fone após o wake. Acrescenta ao PinConfig do ALC256 Layout 58 o verbo EAPD do pino do fone (`0x21`) após o verbo existente do alto-falante (`0x14`).
- Preserva ConfigData, WakeVerbReinit, layout, plataforma e IdleTimeout=5000. Os demais perfis e o kernel de base seguem a RC1.
- A correção do chiado depende de teste físico no Acer após o repouso.

# SimpleHDA-Enhanced 1.0.3 RC1

- Base estável SimpleHDA v1.0.3 (d0f97f9), com a mesma versão de bundle e o identificador `cn.laobamac.SimpleHDA`.
- Layout 58 RC4 para ALC256/Realtek 10EC:0256 incorporado ao backend AppleHDA com AppleALC. A preparação reaplica RC2 → RC3 → RC4 em diretório temporário. Os dois backends consomem a mesma base de PinConfigs.
- O layout mantém as rotas de alto-falante, fone e entrada analógica, os parâmetros de volume e os verbos de wake do RC2. A RC3 retira o DSP herdado da entrada LineIn e a RC4 acrescenta `IdleTimeout=5000`.
- CI compila DEBUG e RELEASE x86_64 e verifica payloads, recursos incorporados, checksums e integridade dos pacotes. As mudanças de versão e do fluxo de publicação da v1.0.4-alpha ficaram fora da RC1.
- Créditos a laobamac (SimpleHDA), vit9696 e colaboradores (AppleALC e Lilu), contribuidores do VoodooHDA e Rodrigo Sales (Layout 58). Veja NOTICE.md e Layout58/reference.
