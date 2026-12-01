# Ferramentas auxiliares

Scripts usados durante o desenvolvimento. Ficam como referência. Foram escritos para a pasta de trabalho da sessão original, por isso alguns caminhos podem ter de ser ajustados antes de os usar.

**`gen_real.py`** — gera um episódio de teste sintético:
- frases de fala reais em tempos conhecidos;
- música por baixo, com níveis variáveis;
- efeitos sonoros e ruído de fundo;
- versões 5.1 (fala no canal central) e estéreo, com a legenda verdadeira.

Uso: `python3 gen_real.py <pasta_saída> <duração_s> <semente>`. Requer `numpy`, `ffmpeg` e as fontes de áudio indicadas no início do script.

**`mksrt.js`** — cria variantes perturbadas da legenda verdadeira (deslocada, com ritmo errado ou por troços) para testar a sincronização automática.

**`shrink.py`** — reduz o modelo Whisper: quantiza a matriz de embeddings do descodificador para int8. Foi usado para preparar os modelos de `site/asr/`, depois partidos em partes de 12 MB.

**`gen_os_test.py`** — gera os dados de ensaio dos testes do OpenSubtitles (t24, t25, t24s) a partir de `tests/media/test/speech_seq3.mkv`, sem as fontes de áudio do `gen_real.py`. Uso: `python3 tools/gen_os_test.py [pasta]` (por omissão `tests/media`). Requer `ffmpeg`.

**`os2_validate.mjs`** — valida, com os esquemas do próprio servidor OpenSubtitles 2.0, os pedidos que o Legendário envia e as respostas simuladas nos testes (gravados pelo `t24.py` com `OS_DUMP`). Requer um clone compilado de `opensubtitles/mcp.opensubtitles.com` (`npm ci && npm run build`), indicado em `OS_MCP_DIR`. Uso: `node tools/os2_validate.mjs <dump.jsonl>` ou `node tools/os2_validate.mjs --args '<json>'`.

**`artifact_index.py`** — gera o `index.html` do artifact (esqueleto + `site/legendario.html`) para publicar com `publish_files`, e mostra o SHA-256 para comparar com o artifact publicado. Ver `CLAUDE.md`, secção 4.

**`os_mcp_test.py`** — diagnóstico do servidor MCP oficial do OpenSubtitles (v1.5.0) a correr localmente. Compara os endereços `/message` e `/json`. Foi este teste que mostrou porque é que o conector do claude.ai tem de usar o `/json` (ver `docs/opensubtitles-issue-4.md` e `CLAUDE.md`, secção 7).
