# Legendário

Leitor de vídeo com legendas, tradução automática para português de Portugal (PT-PT, Acordo Ortográfico de 1990) e ferramentas de edição de legendas, tudo numa só página web.

Projeto pessoal e sem fins comerciais de Rogério Duarte, desenvolvido com o Claude. Código aberto, sob a licença MIT. Versão atual: 20.

## O que faz

- Reproduz vídeo com legendas (SRT, VTT, ASS/SSA, SUB, SBV e TXT, também dentro de ficheiros .zip). Descodifica em tempo real formatos de som que o navegador não suporta, como AC3, E-AC3, DTS e TrueHD.
- «Legendar em PT-PT» num só passo:
  - procura a legenda no OpenSubtitles, usa a legenda incorporada no filme ou transcreve o som (Whisper, só em inglês);
  - traduz com o DeepL ou o Claude e converte PT-BR em PT-PT;
  - acerta os tempos pelas falas do filme;
  - corrige a ortografia (Hunspell com o dicionário pt_PT).
- Tradução em tempo real, com legenda dupla e memória de tradução.
- Sincronização automática e manual.
- Verificação de legibilidade: duração, carateres por segundo, número e comprimento das linhas.
- Corretor PT-PT palavra a palavra, como no Subtitle Edit.
- Preparação do envio de legendas para o OpenSubtitles: ficha com os dados do formulário e legenda pronta a enviar. O envio é feito pelo próprio utilizador, com a sua conta.

## Privacidade

O vídeo é processado no navegador e não sai do computador. Da página saem apenas:

- o texto das legendas, para o DeepL ou o Claude, quando se pede uma tradução;
- a impressão digital e o nome do ficheiro de vídeo, para o OpenSubtitles, quando se procura uma legenda.

## Como usar

### No claude.ai (todas as funções)

O Legendário foi feito para correr como artifact do Claude. Usa os conectores do claude.ai e o próprio Claude para traduzir.

1. Em claude.ai › Definições › Conectores, ligue:
   - **DeepL:** o conector oficial, com início de sessão na sua conta DeepL;
   - **OpenSubtitles:** um conector personalizado com o endereço `https://mcp.opensubtitles.com/mcp` (servidor oficial 2.0) e o cabeçalho `Api-Key` com a sua chave. Só com a chave, os downloads contam como anónimos. Se o seu cliente MCP o permitir, acrescente também os cabeçalhos `X-OpenSubtitles-Username` e `X-OpenSubtitles-Password`: assim, os downloads contam na quota da sua conta.
2. Peça ao Claude para publicar a pasta `site/` como artifact, com as capacidades indicadas no [`CLAUDE.md`](CLAUDE.md) (secção 4).

A chave e o início de sessão do OpenSubtitles ficam guardados apenas no conector. Nunca devem ser colocados na página nem neste repositório.

### No computador (sem conectores)

Requer Python 3. A partir da pasta do repositório:

```bash
python3 tests/mktest.py
python3 -m http.server 8765 --directory site
```

Abra <http://localhost:8765/test.html>. O `mktest.py` gera `site/test.html`, uma cópia da página com o cabeçalho HTML completo e o JSZip local.

Fora do claude.ai não estão disponíveis:

- a tradução com o DeepL ou o Claude;
- a pesquisa no OpenSubtitles;
- a gravação direta de ficheiros. Para guardar uma legenda, use «Copiar conteúdo».

As restantes funções correm no navegador.

## Estrutura

| Pasta ou ficheiro | Conteúdo |
|---|---|
| `site/` | A página (`legendario.html`) e os ficheiros de apoio: reconhecimento de fala, corretor e ffmpeg |
| `tests/` | Testes automáticos (Playwright) e dados de ensaio pequenos; ver [`tests/README.md`](tests/README.md) |
| `tools/` | Scripts auxiliares usados no desenvolvimento; ver [`tools/README.md`](tools/README.md) |
| `docs/` | Relatório de erro enviado ao OpenSubtitles |
| `licenses/` | Textos das licenças dos componentes de terceiros |
| `CLAUDE.md` | Resumo técnico completo: arquitetura, conectores, testes e publicação. O Claude usa-o para retomar o trabalho. |

## Contribuir

Sugestões, relatórios de erros e melhorias são bem-vindos, em português ou em inglês.

- Para relatar um erro ou propor uma funcionalidade, abra uma *issue*.
- Para propor alterações ao código, abra um *pull request* e indique os testes que correu (ver [`tests/README.md`](tests/README.md)).
- Não inclua chaves de API, tokens ou palavras-passe, nem vídeos ou legendas protegidos por direitos de autor.

## Licença

O código do Legendário está sob a licença MIT (ver [`LICENSE`](LICENSE)).

Os componentes de terceiros incluídos mantêm as respetivas licenças: ffmpeg.wasm, ONNX Runtime Web, Whisper, Silero VAD, Hunspell, o dicionário pt_PT do Projeto Natura e o JSZip. Ver [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

## Aviso

O Legendário não está associado ao OpenSubtitles, ao DeepL nem à Anthropic.

Cada utilizador é responsável por respeitar:

- os direitos de autor dos vídeos e das legendas que usa;
- as regras do OpenSubtitles, que não aceita legendas em português traduzidas automaticamente ou por IA.

## In English

Legendário is a single-page web app for watching videos with subtitles, translating subtitles into European Portuguese (pt-PT) and editing them (sync, spell checking and readability checks). It runs as a Claude artifact with the DeepL and OpenSubtitles connectors. Video never leaves the browser.

The code is released under the MIT License. Bundled third-party components keep their own licenses (see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)). Issues and pull requests are welcome in English or Portuguese.
