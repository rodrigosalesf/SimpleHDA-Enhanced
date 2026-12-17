# Proveniência do Layout 58

O patch RC2, os scripts RC3/RC4, o medidor de bateria, o histórico final e o workflow de referência foram preservados da revisão [372d0a4](https://github.com/rodrigosalesf/Acer-Aspire-5-A515-57-AppleALC/tree/372d0a43cda219ebbb988e4b89a78129407a7208). O workflow arquivado em reference/ é material de referência. O histórico TESTS.md e a licença acompanham a revisão [fe7a880](https://github.com/rodrigosalesf/Acer-Aspire-5-A515-57-AppleALC/tree/fe7a8802cc5a298ae94856e17985507309d2a777).

`zsh Tools/build.zsh Debug Release` usa a lista de revisões do VendorVersions.json. Depois de Tools/setup.py verificar os checkouts, Tools/layout58.py prepara os quatro arquivos do patch fora do checkout e grava a sobreposição em Generated/Layout58. Tools/prepare_alc.py e Tools/prepare_voodoo.py usam essa sobreposição; os demais recursos vêm diretamente do vendor fixado. O verificador compara a base de pinos e os mapeamentos ALC256 com o original.
