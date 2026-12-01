# Testes automáticos do Legendário

Testes de navegador com **Playwright (Python) + Chromium**, contra a página servida localmente. O `window.claude` (DeepL, Claude, OpenSubtitles) é simulado dentro de cada teste; nenhum teste usa os conectores reais.

## Como correr

A partir da raiz do repositório:

1. Gerar a página de testes, com o JSZip local e o gancho `window.__d`, que expõe o estado interno:

   ```bash
   python3 tests/mktest.py
   ```

2. Arrancar o servidor local e deixá-lo a correr em segundo plano:

   ```bash
   python3 -m http.server 8765 --directory site
   ```

3. Correr um teste:

   ```bash
   python3 tests/tinit.py
   python3 tests/t16.py
   ```

Os dados de ensaio são procurados em `tests/media/`. Para usar outra pasta, defina a variável `LEGENDARIO_MEDIA`.

## Lista de testes

| Teste | O que verifica | Dados necessários |
|---|---|---|
| `tinit.py` | Arranque da página sem erros de JavaScript (deve imprimir `[]`) | nenhum |
| `t16.py` | v14: tradução em tempo real com DeepL simulado (prioridade à posição atual, salto, falhas, legenda dupla, memória, parar, anular). Contém o `MOCK` base usado por t17–t21 e `shot.py` | `media/test/` ✔ |
| `t18.py` | v14: filme sem legendas; transcrição do som com as linhas a aparecer e a ser traduzidas | `media/test/speech_seq3.mkv` ✔ (e os modelos em `site/asr/`) |
| `t20.py` | v15: corretor PT-PT (Hunspell AO90): erros comuns, revisão palavra a palavra, corretor final no fluxo automático | `media/test/` ✔ |
| `t21.py` | Linhas sem tradução (o DeepL devolve vazio) com o Claude indisponível | `media/test/enSo.srt` ✔ |
| `shot.py` | Capturas de ecrã gerais (computador e telemóvel) | `media/test/en400.srt` ✔ |
| `t6.py` | Tradução com DeepL/Claude simulados (versão inicial). O seu `MOCK` é usado pelo `t15.py` | nenhum |
| `t12.py` | Sincronização automática de uma legenda perturbada; mede o erro | `media/real/` ✘ |
| `t13.py` | Reprodução com som convertido (AC3): relógio pelo som, vídeo acompanha, procura | `media/real/ep1/` ✘ |
| `t14b.py` | Verificação automática ao abrir a legenda e botão «Acertar agora»; vozes de fundo | `media/real/` ✘ |
| `t15.py` | «Legendar em PT-PT» com a legenda do próprio filme atrasada 1,6 s (corrigida antes de traduzir) | `media/real/ep2/` ✘ |
| `t17.py` | v14: legenda incorporada atrasada 1,6 s; tudo automático (tradução em tempo real e acerto dos tempos) | `media/real/` ✘ |
| `t19.py` | v14: vídeo aberto mais legenda em ficheiro de outra versão; tradução e acerto automático | `media/real/` ✘ |
| `t22.py` | v16: som descodificado em tempo real (AC3/E-AC3): arranque, salto, pausa, ritmo, deriva, faixas | `media/real/` ✘ |
| `t23.py` | v16: DTS, TrueHD, MP2, WMA (tempo real) e AAC (direto) | `media/real/codecs/` ✘ |
| `t24.py` | v17/v20: OpenSubtitles (pesquisa por impressão digital e nome, lista, «Usar», modo automático, «Anular», falhas) com o servidor OpenSubtitles 2.0 simulado: todos os campos reais e erros por rejeição, `isError` ou texto. Com `OS_DUMP=<ficheiro>`, grava os pedidos e as respostas para validação (ver abaixo) | `media/os_test/` e `media/real/ep1`, `ep4` ✘ (gerar com `tools/gen_os_test.py`) |
| `t24s.py` | Capturas de ecrã do painel do OpenSubtitles (largo e telemóvel); usa o `t24.py` | como o `t24.py` ✘ |
| `t25.py` | v18–v19: «Preparar envio p/ OpenSubtitles»: ficha pela ordem do formulário (idioma, IMDb, FPS, nome da versão, caixas, tradução, origem, avisos, incluindo a regra do OpenSubtitles sobre traduções automáticas), identificação a pedido, .zip com a legenda e a ficha, «Copiar dados». Cenários P1 (sem legenda) e P4 (só legenda) correm só com `media/test/` | `media/test/` ✔ (P1, P4); como o `t24.py` ✘ (P2, P3, P6) |

Legenda da última coluna:
- ✔ dados incluídos no repositório;
- ✘ dados não versionados (ver abaixo).

## Dados de ensaio não versionados

São vídeos sintéticos grandes (20 a 50 MB cada), por isso ficaram fora do repositório.

**`media/real/`** — gerada com `tools/gen_real.py` e `tools/mksrt.js`:
- Episódios `ep1` a `ep4`, com frases de fala reais em tempos conhecidos, música, efeitos e ruído. Cada um existe em versão 5.1 e estéreo e tem a legenda verdadeira (`truth.json`, `truth_cues.json`).
- Variantes de legenda: `ok`, `piece`, `rate`, `wrong` e `late`.
- Pasta `codecs/` com o mesmo som noutros formatos: AAC, DTS, MP2, TrueHD, WMA.

As fontes de áudio usadas (amostras do LibriSpeech e do librosa, ficheiros de teste do sherpa-onnx, discurso de JFK) também não estão incluídas.

**`media/os_test/`** — cópias de `real/ep1/ep1_sub.mkv` e `real/ep4/ep4_20.mkv`, com nomes de versões reais:
- `Chicago.Fire.S14E03.1080p.WEB.h264-ETHEL.mkv`
- `Chicago.Fire.S13E05.720p.HEVC.x265-MeGusta.mkv`
- `Serie.Teste.S02E05.720p.WEB-GRP.mkv`

Os testes com ✘ correm de novo depois de estas pastas serem geradas outra vez. Os números esperados podem variar ligeiramente, porque os vídeos novos não são idênticos aos originais.

**Testes do OpenSubtitles (t24, t25, t24s) sem as fontes de áudio** — `python3 tools/gen_os_test.py` cria `media/real/ep1` e `ep4` (`truth_cues.json`) e os três vídeos de `media/os_test/` a partir de `media/test/speech_seq3.mkv` (os dois episódios Chicago Fire com legenda inglesa incorporada; o Serie.Teste sem legendas). Basta isto para todos os cenários de t24 e t25.

**Validar com os esquemas do servidor OpenSubtitles 2.0:**

```bash
OS_DUMP=/tmp/os.jsonl python3 tests/t24.py U,A,B,C,D,E,F,G
OS_MCP_DIR=<clone compilado de opensubtitles/mcp.opensubtitles.com> node tools/os2_validate.mjs /tmp/os.jsonl
```

Na v20 (2026-11-30): 32 pedidos e 22 respostas simuladas, todos aceites pelos esquemas do servidor 2.0.3.
