# SimpleHDA-Enhanced 1.0.3 RC6

- Confere o retorno analógico também durante a ativação de áudio, corrigindo exclusivamente os dois bits de retorno se tiverem sido reativados.
- Registra as consultas de presença do P2 e a programação de controle dos pinos do fone e dos alto-falantes pelo AppleHDA. Mantém os verbos, as rotas e o HAL da RC5.

# SimpleHDA-Enhanced 1.0.3 RC5

- Desativa os dois retornos analógicos do pino 0x1a para o fone e os alto-falantes pelo coeficiente 0x36, preservando os demais bits e a rota do microfone no pino 0x19. O IORegistry mostra o valor antes e depois. Cada acesso seleciona novamente o índice do coeficiente.

- Envia o pulso de detecção na primeira ativação e no wake mesmo se a leitura inicial do pino 0x21 estiver desatualizada. Registra a leitura antes e depois.
- A RC4 demonstrou a divergência entre o estado inicial do pino e a saída de fones publicada pelo CoreAudio neste Acer.

# SimpleHDA-Enhanced 1.0.3 RC4

- Para o Acer 1025:1616 com ALC256 revisão 0x100002 e shdaid=58, reinicia a detecção do fone conectado na ativação inicial e no retorno do repouso.
- Usa o pulso de detecção documentado pelo ALSA para ALC256. O IORegistry publica o estado e as leituras do coeficiente de detecção. A ausência de chiado precisa de validação analógica.
- Mantém a configuração de idle da RC3 para isolar o efeito desta mudança.

# SimpleHDA-Enhanced 1.0.3 RC3

- Variante de diagnóstico de retomada que isola `IdleTimeout=5000`. Restaura o comportamento padrão de idle do AppleHDA ao omitir a chave, com a topologia e os PinConfigs da RC1.
- A RC2 confirmou que acrescentar EAPD do fone sozinho não eliminou o chiado no Acer. Esta variante requer teste físico após o repouso.

# SimpleHDA-Enhanced 1.0.3 RC1

- Base estável SimpleHDA v1.0.3 (d0f97f9), com a mesma versão de bundle e o identificador `cn.laobamac.SimpleHDA`.
- Layout 58 RC4 para ALC256/Realtek 10EC:0256 incorporado ao backend AppleHDA com AppleALC. A preparação reaplica RC2 → RC3 → RC4 em diretório temporário. Os dois backends consomem a mesma base de PinConfigs.
- O layout mantém as rotas de alto-falante, fone e entrada analógica, os parâmetros de volume e os verbos de wake do RC2. A RC3 retira o DSP herdado da entrada LineIn e a RC4 acrescenta `IdleTimeout=5000`.
- CI compila DEBUG e RELEASE x86_64 e verifica payloads, recursos incorporados, checksums e integridade dos pacotes. As mudanças de versão e do fluxo de publicação da v1.0.4-alpha ficaram fora da RC1.
- Créditos a laobamac (SimpleHDA), vit9696 e colaboradores (AppleALC e Lilu), contribuidores do VoodooHDA e Rodrigo Sales (Layout 58). Veja NOTICE.md e Layout58/reference.
