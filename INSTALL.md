# Instalação da RC6 no Acer Aspire 5 A515-57

Use o ZIP RELEASE para o primeiro teste no Tahoe 26.7.3 (25G342, Darwin 25). Confirme o SHA-256 em `SHA256.txt`. A variante DEBUG serve para coletar logs.

1. Faça backup da EFI atual e prepare uma cópia inicializável em USB. Edite essa cópia e mantenha a EFI funcional como caminho de retorno.
2. Copie `SimpleHDA.kext` do ZIP para `EFI/OC/Kexts`, substituindo a SimpleHDA anterior. Em `Kernel → Add`, mantenha `Lilu.kext` 1.7.1 ou superior antes da entrada única de SimpleHDA. O exemplo `OpenCore-Kernel-Add.plist` contém os caminhos da entrada x86_64, com `MinKernel=25.0.0`. A faixa interna da SimpleHDA 1.0.3 é Darwin 25–27. A RC6 tem o Tahoe como alvo de validação física.
3. Desative a entrada de `AppleALC.kext` externa e retire sua pasta da EFI de teste. Desative VoodooHDA externa e outras soluções de restauração da AppleHDA nessa EFI. Preserve TGLDmic-Enhanced e WhateverXe-Enhanced na configuração em uso.
4. Em `Kernel → Quirks`, configure `DisableLinkeditJettison=true`. Em `boot-args`, adicione `shdaid=58 shda-lang=pt_BR` e retire `-shdavd` e o antigo `alcid=` usado para essa placa. `shdaid` tem precedência. Se a injeção existente no caminho `PciRoot(0x0)/Pci(0x1f,0x3)` definir o layout, o valor de referência é `3A000000` como Data.
5. Valide o plist com `ocvalidate` da mesma versão do OpenCore. Inicialize pela EFI USB e siga TEST-RESULTS.md antes de migrar a EFI interna. Mantenha o estado do HAL opcional igual ao do teste de referência.

Para reverter, inicialize pela EFI original. Se precisar restaurar a cópia de teste, recoloque o par SimpleHDA anterior + AppleALC RC6 e os boot-args do backup.
