# Textos adicionais do jogo

O lote em `textos-adicionais/batch-0001.jsonl` contém as notas 1.2.112 e 1.2.113 e a dica inicial de movimento. Use `id`, `revision` e `ptbr` na entrega revisada. Preserve as tags `<size>` e os quatro marcadores de tecla do tutorial. A data em inglês da versão 1.2.113 contém o nome de um traje no lugar do mês. Consulte a versão chinesa para corrigir essa data.

Os IDs desse lote identificam a entrega de tradução. As traduções ficam em `textos-adicionais/batch-0001.ptbr.jsonl`. O build padrão usa as tabelas nativas. A edição completa inclui um complemento MelonLoader que lê as notas e a dica em tempo de execução.

As notas foram encontradas na tabela de strings IL2CPP junto com suas versões chinesas. A referência anterior termina em `startGameTipDesc327`. A instalação tem chaves adicionais até `startGameTipDesc340`. Para usar `ModExcel`, valide o par chave e ID de cada nota na tabela carregada pelo jogo. Para o tutorial, confira a resolução do texto via `ConfGuideBaseEx.text` e preserve a substituição de teclas em tempo de execução.

O complemento reutiliza traduções aprovadas do lote principal. Ele resolve chaves do DLC por `GameTool.LS` e `ConfLocalTextEx.text` e aplica rótulos em telas específicas do DLC. Foram conferidos no jogo as notas, o menu do DLC e exemplos de nomes, descrições e afixos da Enciclopédia. A dica de movimento ainda precisa de confirmação visual.

Depois de gerar `PTBR.zip` com `build-mod`, execute `python translation-work/build_extra_mod.py --game-root CAMINHO_DO_JOGO` no Windows com o SDK do .NET e as bibliotecas do MelonLoader 0.5.4 x64 disponíveis na instalação. O resultado é `translation-work/local/PTBR-Completo.zip`. Os dois pacotes têm como destino inicial o GitHub. A edição completa instala o complemento em `Mods/` para carregá-lo já na abertura, inclusive antes de entrar num save.

Para reproduzir a extração no Windows, execute `python translation-work/extract_extra.py --game-root CAMINHO_DO_JOGO`. O comando devolve JSONL na saída padrão.
