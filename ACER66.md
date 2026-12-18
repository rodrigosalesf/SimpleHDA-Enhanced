# Acer A515-57 · SimpleHDA 1.0.3 RC6 + ALC256

No macOS Tahoe 26.7.3, o áudio analógico voltou a funcionar com o layout 66 e os recursos de HDMI do [WhateverXe-Enhanced](https://github.com/rodrigosalesf/WhateverXe-Enhanced/releases/tag/v0.9.0-enhanced-acer.1) habilitados. O TGLDmic é um componente separado.

Use uma EFI USB recuperável. Siga [INSTALL](INSTALL.md) com o layout 66. Use uma única entrada SimpleHDA após Lilu, sem AppleALC externa. Mantenha o HAL e as entradas de microfone existentes. Teste alto-falantes, fone, entrada e TV antes de migrar. Para voltar, restaure a EFI anterior completa.

The embedded provider selects layout and platform resources by the requesting codec. The digital driver keeps its native data. For ALC256, check SimpleHDALayoutDelivered (1889) and SimpleHDAPlatformDelivered (456) in IORegistry. These counters report delivery in bytes. Verify audible output separately. Other codecs and other machines need independent testing.

Build from the tagged source on Intel macOS with Xcode using `zsh Tools/build.zsh Release`. Output is in `Build/Release/SimpleHDA.kext`.

Credits: laobamac/SimpleHDA, Acidanthera (Lilu, AppleALC and MacKernelSDK), lgs3137 (ALC256 layout 66), TGLDmic contributors and the Acer testers. See [NOTICE](NOTICE.md).
