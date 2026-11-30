# Legendário — instruções para o Claude

Resumo técnico para retomar o projeto numa sessão nova. Atualizado a 2026-11-30 (versão 19 publicada; repositório público, com licença MIT).

## 1. O que é

- Aplicação web **pessoal** do Rogério (sem fins comerciais): leitor de vídeo com legendas ao estilo VLC/PotPlayer, ferramentas do Subtitle Edit e tradução automática para **português de Portugal (PT-PT, AO90)**.
- Uma só página HTML (`site/legendario.html`, cerca de 2210 linhas) com ficheiros de apoio (`site/asr/`, `site/dic/`, `site/ff/`), publicada como artifact do Claude:
  - **Página:** https://claude.ai/artifact/EpJFHoSXhjUh9hk97vVPx6
  - **Código:** repositório público https://github.com/rogerioduartemail-hub/Legendario (licença MIT).
  - **Versão atual:** 19 (id 1794164664-4e62, etiqueta «Envio: regras do OpenSubtitles»).
- O vídeo é processado no navegador e não sai do computador. Saem da página apenas: o texto das legendas (para o DeepL ou o Claude) e a impressão digital e o nome do ficheiro de vídeo (para o OpenSubtitles).

## 2. Regras obrigatórias

- **Utilizador:** tratar apenas por «Rogério»; comunicação formal em PT-PT. Todo o texto da interface em PT-PT (AO90).
- **Credenciais:** nunca pedir, aceitar, repetir ou guardar palavras-passe, chaves de API ou tokens, nem na conversa, nem na página, nem neste repositório.
  - A chave do OpenSubtitles existe apenas no conector do claude.ai (cabeçalho `Api-Key`).
  - Nunca passar `username`, `password` ou `user_api_key` às ferramentas do OpenSubtitles (aceitam-nos, mas não se usam).
  - Inícios de sessão (GitHub, OpenSubtitles, etc.) são sempre feitos pelo Rogério, no navegador.
- **Repositório:** público, com licença MIT (decisão do Rogério de 2026-11-30). Tudo o que se grava aqui fica visível para qualquer pessoa:
  - nunca gravar credenciais, dados pessoais, nem vídeos ou legendas protegidos por direitos de autor;
  - antes de cada commit, confirmar que o que se vai gravar não contém chaves nem tokens;
  - ao acrescentar um componente de terceiros, registá-lo em `THIRD_PARTY_NOTICES.md`, com a versão, a licença e a origem;
  - fazer os commits com o Rogério como autor (`Rogério Duarte <334179255+rogerioduartemail-hub@users.noreply.github.com>`) e o Claude como coautor, para que contem na atividade dele no GitHub.
- **Manter tudo atualizado (pedido do Rogério, 2026-11-08):** depois de cada alteração ao Legendário, atualizar sempre:
  1. este repositório no GitHub (commit e push);
  2. a página Notion «Legendário» (https://app.notion.com/p/4124d6df0365815b8c14c3388697e13d), que é um rascunho privado. Atualizar o estado atual (versão e data), «O que faz», o histórico de versões e os pendentes, com o mesmo estilo da página.

## 3. Estrutura do repositório

```
site/legendario.html   página publicada (no artifact chama-se index.html)
site/jszip.min.js      cópia local do JSZip, só para os testes (a página usa o cdnjs, versão 3.10.1)
site/asr/              reconhecimento de fala: Whisper tiny.en/base.en (exportação sherpa-onnx),
                       onnxruntime-web (ort.min.js + ort-wasm-simd.wasm), Silero VAD (silero.wasm),
                       tokenizador (tok.json), manifesto (models.json), motor (asr.js)
site/dic/              corretor: Hunspell em WebAssembly (hunspell.js) + dicionário pt_PT (.aff/.dic em .txt)
site/ff/               ffmpeg no navegador: ffmpeg-core.js + core-gz.wasm (comprimido em gzip)
tests/                 testes automáticos (Playwright + Python); ver tests/README.md
tests/media/test/      dados de ensaio pequenos (versionados)
tools/                 scripts auxiliares usados no desenvolvimento; ver tools/README.md
docs/                  relatório de erro enviado ao OpenSubtitles (issue n.º 4)
LICENSE                licença MIT do código próprio
THIRD_PARTY_NOTICES.md componentes de terceiros: versões, licenças, origem e alterações
licenses/              textos das licenças GPL-2.0, LGPL-2.1 e MPL-1.1 (componentes de terceiros)
```

Notas sobre os ficheiros de apoio (por causa das regras dos artifacts: tipos de ficheiro web e tamanho máximo por ficheiro):
- Os modelos ONNX estão partidos em partes de 12 MB com extensão `.wasm`; `models.json` lista as partes de cada modelo (tiny cerca de 43 MB, base cerca de 81 MB).
- O dicionário tem extensão `.txt`.
- O núcleo do ffmpeg é descomprimido no navegador com `DecompressionStream("gzip")`.

## 4. Publicação (artifact)

- **Contract fixado em `0.2.90`.** Não atualizar sem testar; em 2026-11-07 a mais recente era a 0.2.96.
- **Capabilities declaradas:**
  ```json
  {"downloads":{},"mcp":{"servers":[{"server":"DeepL","tools":["translate-text","correct-text"]},{"server":"OpenSubtitles","tools":["search_subtitles","download_subtitle"]}]},"sample":{}}
  ```
- A página começa por `<title>Legendário</title>`, sem doctype (o artifact acrescenta o esqueleto); `tests/mktest.py` verifica isto.
- **Para publicar uma versão nova:**
  1. Numa conversa nova, ler primeiro o artifact com `Artifact` (`action: "read"`, `url` acima). Sem isto, a publicação é recusada.
  2. Editar `site/legendario.html` e correr os testes relevantes.
  3. Publicar com `Artifact`:
     - `url`: o endereço do artifact (secção 1);
     - `file_path`: `site/legendario.html`;
     - `label`: curta, em PT-PT.
     - Omitir `capabilities` e `contract` para os manter.
     - Os ficheiros de apoio já publicados mantêm-se. Só se enviam em `files` os que mudarem (por exemplo `{"asr/asr.js": "site/asr/asr.js"}`).
  4. Gravar no repositório (commit e push) com a mesma descrição.
  5. Atualizar a página Notion «Legendário» (secção 2).

## 5. Arquitetura da página

- **Organização do código:**
  - Um só `<script>` (função autoexecutável) dividido em secções marcadas por `/* ---------- Nome ---------- */`.
  - Os números de linha mudam; procurar pelo nome da secção.
  - `$` é o atalho para `document.querySelector`.
- **Separadores da interface:** Legendas (`edit`), Traduzir (`tr`), Sincronizar (`sync`), Verificar (`check`), Guardar (`exp`).
- **Estado global principal:**
  - `cues`: lista de `{s, e, t, orig?}`, em segundos (`orig` guarda o original quando há tradução).
  - Ficheiro e versões: `fileName`, `subKey`, `undo` (instantâneos com `snap()`/`doUndo()`), `cuesGen` (aumenta a cada legenda carregada).
  - `subOrigin`: origem da legenda (`file`, `embedded`, `embedded-user`, `os`, `asr`).
  - Para «Preparar envio»: `trBy` (motores que traduziram a legenda atual: `DeepL`, `Claude`; registados em `trBatch`), `subSrcName` (nome do ficheiro de origem), `subT0` e `subSig0` (tempos e texto ao abrir, para saber se foi sincronizada ou alterada). São repostos em `loadCues` (exceto `trBy` na origem `asr`) e em `clearSubs`.
  - `VS`: vídeo analisado; `VS.video` = `{fps, w, h}` e `VS.dur` (segundos), lidos por `ffProbe`.
  - `RT`: tradução em tempo real.
  - `TM`: memória de tradução.
  - `SP`: corretor.
  - `RA`: descodificador de som.
  - `OSUB`: OpenSubtitles.
- **Workers criados a partir de texto (Blob URL):**
  - ffmpeg (`FF`: análise, extração e conversão);
  - som em tempo real (`RAF`/`RA`);
  - Whisper (`ASR`);
  - Silero VAD (`VADW`);
  - sincronização (`SYW`);
  - corretor (`SPELL_WORKER`).
- **Capacidades do Claude:**
  - `cap(name)` chama `window.claude.use(name)` e desiste ao fim de 12 s.
  - Usa `mcp` (DeepL e OpenSubtitles), `sample` (Claude, para tradução, conversão PT-BR→PT-PT e revisão) e `downloads` (guardar ficheiros).
  - Mensagens de erro em `CL_ERR`, `DL_ERR` e `OS_ERR`.
- **Armazenamento local (localStorage), sempre dentro de try/catch:**
  - `legendario`: sessão (`cues`, `fileName`, `subKey`), recuperável com o botão «Recuperar «nome»», que aparece quando não há legenda nem vídeo abertos.
  - `legendario_tm`: memória de tradução, cortada perto de 2,5 MB.
  - `legendario_userdict`: dicionário do utilizador.
  - `legendario_dual`, `legendario_auto2`, `legendario_fix`: preferências (legenda dupla, modo automático, correções finais).

### Secções (por ordem no código) e funções principais

| Secção | Funções principais / notas |
|---|---|
| Estado, Tempo | `loadSample` (exemplo inicial), `fmt`, `parseT` |
| Leitura de formatos | `parseAny`: SRT, VTT, ASS/SSA, SUB, SBV, TXT (também dentro de .zip); `decode` deteta UTF-16, UTF-8 ou Windows-1252 |
| Escrita de formatos | `build`, `stripTags` |
| Histórico e sessão | `snap`, `doUndo` (também repõe a origem anterior depois de «Usar» do OpenSubtitles), `save` |
| Relógio e áudio externo | `now`, `seekTo`, `tick`, `syncAud` (relógio pelo vídeo, pelo som convertido ou interno) |
| Lista | `renderList`, `renderAll`, `setSel` |
| Abrir ficheiros | `openVideo`, `openSub`, `loadCues(res, name, msg, origin)`, `clearSubs` |
| OpenSubtitles | ver secção 7 |
| Conversor (ffmpeg) | `ffLoad`, `ffProbe`, `ffRun` |
| Som em tempo real | `raStart`, `raPump`, `raDrift`, `audioUse`: AC3, E-AC3, DTS, TrueHD, MP2, WMA descodificados em tempo real, como os «codecs alargados» do VLC |
| Análise do vídeo | `analyseVideo`, `renderVinfo`, `runJob` (extração de legendas incorporadas) |
| Sincronização automática v2 | `syMask` (máscara de fala Silero), `syGlobal` (FFT), `syPiecewise` (por troços), `syAutoBest`, `syConfidence` |
| Deteção de fala | `startVad`, `ensureSpeech` (Silero; alternativa heurística) |
| Sincronização: interface | `autoSync`, `applySync`, `autoCheck` (verificação ao abrir a legenda e botão «Acertar agora») |
| Controlos, Sincronizar | `shift`, `nudge`, sincronizar por dois pontos, alterar frame rate |
| Verificar | `findIssues`: linhas vazias, fim antes do início, sobreposições, duração inferior a 0,7 s ou superior a 7 s, mais de 21 carateres/s, mais de 2 linhas ou de 42 carateres por linha |
| Traduzir | `engine`, `trGo`, `trBatch`, `dlCall` (DeepL), `clCall` (Claude), memória `tmGet`/`tmPut` |
| Estado do DeepL | `dlCheck` |
| Reconhecimento de fala | `transcribeFilm`, `asrCuesFrom` (Whisper no navegador; só inglês) |
| Tradução em tempo real | `rtRun`, `rtLane`, `rtPick`: traduz primeiro a zona que está a ser vista, como no PotPlayer; legenda dupla |
| Do filme à legenda em PT-PT | `autoPT`: ver secção 6 |
| Correções propostas | `renderSugg`: lista comum do corretor, do DeepL e do Claude |
| Corretor PT-PT | `spStart`, `spNext`, `fixCommon`, `ptFinalFix`: Hunspell AO90, revisão palavra a palavra como no Subtitle Edit |
| Guardar | `renderPreview`; guardar entrega sempre um .zip (a janela do artifact não guarda .srt diretamente) |
| Preparar envio para o OpenSubtitles | `osPrep`, `upCollect`, `upRows`, `upRender`, `upText`, `upSave`, `upCopy`, `fpsForm`, `upRel`: ver secção 7 |
| Arranque | `loadSample()`, `renderAll()`, `osCheck()` |

## 6. Fluxo «Legendar em PT-PT» (`autoPT`)

1. Sem vídeo nem legenda: pede para abrir o filme.
2. Analisa o vídeo: faixas de som e legendas incorporadas.
3. Se ainda não há legenda e não foi pedido reconhecimento de fala:
   - procura no OpenSubtitles (`osAuto`), por ordem PT-PT, PT-BR, EN;
   - se o filme já tem legenda incorporada noutra língua, procura apenas PT-PT.
4. Sem legenda em lado nenhum: transcreve o som (`transcribeFilm`) e traduz as linhas à medida que aparecem (`rtRun`).
5. Se há legenda incorporada, extrai-a (`runJob`). Se não estiver em PT-PT, tenta ainda o PT-PT no OpenSubtitles.
6. `guessLang`:
   - se já está em PT-PT, não traduz;
   - caso contrário, traduz com `rtRun` pela ordem `engOrder()`: primeiro o motor escolhido no separador Traduzir (DeepL por omissão; também há Claude e manual), depois o outro como alternativa. O PT-BR é sempre convertido pelo Claude.
7. Acerta os tempos (`autoSync`). O mínimo para corrigir é 0,3 s nas legendas incorporadas.
8. Aplica as correções do corretor (`ptFinalFix`), se a opção estiver ligada.
9. Mensagem final (`finishTr`):
   - indica a origem da legenda e eventuais avisos;
   - «Anular» repõe o estado anterior.

## 7. OpenSubtitles (conector)

**Configuração no claude.ai**
- Conector personalizado chamado `OpenSubtitles`, sem início de sessão.
- URL: `https://mcp.opensubtitles.com/json`.
- Cabeçalho `Api-Key`: chave da conta do Rogério, guardada só no conector.
- Quota: 100 transferências por dia, repostas às 23:59:59 UTC.

**Ferramentas**
- `search_subtitles`: `query`, `imdb_id`, `tmdb_id`, `parent_imdb_id`, `parent_tmdb_id`, `season_number`, `episode_number`, `year`, `moviehash`, `moviebytesize`, `languages` (a página usa `"en,pt-BR,pt-PT"`), `machine_translated`, `ai_translated`, `hearing_impaired`, `foreign_parts_only`, `trusted_sources`, `order_by`, `order_direction`.
- `download_subtitle`: `file_id` (número, obrigatório), `file_name`, `force_download`, `in_fps`, `out_fps`, `timeshift`.

**Respostas**
- Pesquisa: texto `## Search Results: N subtitles found … **Raw data:**` seguido de um bloco ```json com `{total_results, total_pages, current_page, per_page, subtitles:[…]}`. Cada legenda tem:
  - `subtitle_id`, `language`;
  - `movie_info{title, movie_name, year, imdb_id, tmdb_id, season_number, episode_number, parent_title, parent_imdb_id, parent_tmdb_id}`;
  - `quality_info{download_count, new_download_count, hearing_impaired, hd, fps, votes, points, ratings, from_trusted, foreign_parts_only, ai_translated, machine_translated}`;
  - `upload_info{upload_date, uploader_name, uploader_rank, release, comments}`;
  - `files[{file_id, file_name}]`, `webpage_url`, `view_online`.
- Download: `{file_id, file_name, content, force_download, download_info{requests_used, requests_remaining, reset_time, reset_time_utc, message}}`.
- Erros do servidor: texto `Error: …` (não rejeita).
- Em `mcp.callTool`, o `payload` é o `structuredContent`; se não houver, é o primeiro bloco de texto convertido de JSON ou, em último caso, o texto tal como vem. Os erros do MCP rejeitam com `code`. A permissão chama-se `mcp:OpenSubtitles`.

**Lógica na página**
- `osHash`: tamanho do ficheiro + somas de 64 bits (little-endian) dos primeiros e últimos 64 KB.
- `osSearch` faz em paralelo a pesquisa pela impressão digital e pelo nome (`osParseQ`: «Nome SxxEyy», «NxNN», «Nome ANO») e junta os resultados.
  - Confiança: um resultado conta se o título, temporada, episódio e ano baterem certo (`osMatch`).
  - Os resultados só pela impressão digital contam apenas se o nome não identificar o título e a impressão digital apontar para um único título (há impressões digitais «poluídas»).
- Ordenação (`osCmp`): legendas só de partes estrangeiras por último; depois língua, tradução automática, mesma versão (release), impressão digital, legendas para surdos, transferências.
- `osBest` escolhe a melhor; `osApply` grava com o nome `<vídeo>.<pt|pt-BR|en>.<ext>`.
- Mensagens de erro (`osErr`):
  - `server_bug`: ano nulo, ver abaixo;
  - `quota`: 429 ou limite;
  - `bad_key`: 401 ou chave inválida;
  - os restantes códigos do MCP.
  - Quando o problema é do servidor, o botão «Abrir no site» passa a principal.
- `osCheck` (no arranque) deteta se o conector está ligado e autorizado.
- `osItem` normaliza as duas formas de resposta (conector e API) e guarda também `imdb`, `pimdb` (série) e `upl` (quem enviou).

**Envio de legendas (separador Guardar, botão «Preparar envio p/ OpenSubtitles»; v18, corrigido na v19)**
- **Regra do OpenSubtitles (verificada no formulário a 2026-11-08):** não aceita legendas traduzidas automaticamente ou por IA em português (`por`), português do Brasil (`pob`), inglês (`eng`), neerlandês (`dut`) e polaco (`pol`). O formulário mostra «Machine translated (AI) subtitles are not accepted for …». Para espanhol, francês, alemão, italiano, russo e português de Moçambique (`pom`) há uma caixa «tradutor automático». No Legendário, `UP_NOAI` marca estas línguas e o painel mostra um aviso a vermelho («não deve ser enviada»).
- O conector não envia legendas. O envio é feito pelo Rogério, com a conta dele, no formulário do opensubtitles.org. A sessão inicia-se com reCAPTCHA; o Rogério entra sempre por si. As legendas passam do .org para o .com de 3 em 3 horas.
- A aplicação OpenSubtitles Uploader usa a interface antiga do .org, que desde janeiro de 2024 só funciona com conta VIP. Por isso deixou de ser recomendada. A conta é a mesma no .org e no .com.
- **Formulário** `https://www.opensubtitles.org/pt/upload` (POST multipart, `action=uploadTitles`):
  - campos `sublanguageid` (`por` = «Português (pt)»), `IDMovieImdb` (só algarismos, ID do **episódio**), `MovieFPS` (23.976, 23.980, 24.000, 25.000, 29.970, 30.000, 50.000, 59.940, 60.000);
  - `MovieReleaseName` (o valor inicial é um exemplo que tem de ser apagado), `MovieAka`, `SubAutorComment`, `SubTranslator`;
  - caixas `HearingImpaired`, `HighDefinition`, `ForeignPartsOnly`; ficheiro `subs[]`.
  - Pelo endereço só se pré-preenchem o IMDb e a língua: `/pt/upload/idmovieimdb-<n>/sublanguageid-<código>`. O resto não é aceite pelo endereço.
- **Painel (`osPrep`), pela ordem do formulário:** Título; Idioma (rótulo do formulário); ID no IMDB (episódio e série, da lista do OpenSubtitles; se ainda não houver pesquisa para o vídeo, faz uma, que não gasta downloads); FPS no formato da lista (`fpsForm`); Nome Original sem marcas de sites como «[EZTVx.to]» (`upRel`); Caixas a marcar (alta definição a partir de 720 linhas, surdos por `hiGuess`, tradutor automático só nas línguas onde é aceite); Ficheiro da legenda `<vídeo>.<pt|pt-BR|en>.srt`; Tradução (motores em `trBy`); Origem.
- Seguem-se o campo «Comentar» (sugestão editável) e os avisos: tradução automática ou transcrição por IA numa língua não aceite, falta o vídeo, problemas do separador Verificar, linhas por traduzir, língua não identificada, legenda do OpenSubtitles sem alterações ou só com alterações de texto.
- **Botões:** «Abrir o formulário de envio» (com IMDb e língua no endereço), «Copiar dados» (ficha em texto) e «Guardar legenda e ficha (.zip)» (`<vídeo>.envio-opensubtitles.zip`: legenda .srt em UTF-8 com BOM e ficha .txt).
- **Envio feito pelo Claude, se o Rogério pedir:**
  1. O Rogério cola a ficha («Copiar dados») na conversa.
  2. O Claude abre o formulário no navegador da aplicação (o site opensubtitles.org tem de estar autorizado) e preenche os campos.
  3. O Rogério escolhe o ficheiro .srt.
  4. O Claude só carrega em «Enviar» depois da confirmação do Rogério e nunca para legendas abrangidas pela regra acima.

**Problemas conhecidos do servidor oficial**
- Ano nulo: pesquisas de episódios recentes falham com `Error: Invalid parameters: …year: Expected number, received null`, por exemplo Chicago Fire T14. O erro foi comunicado em https://github.com/opensubtitles/mcp.opensubtitles.com/issues/4 (2026-11-08); o texto está em `docs/`. Quando for corrigido, a página funciona sem alterações.
- O endereço `/message` não funciona com o claude.ai (resposta com dupla fragmentação); por isso usa-se `/json`. O PR n.º 3 do repositório deles corrige o `/message`, acrescenta `/mcp` e **remove `/json`**. Se o conector deixar de funcionar, mudar o URL para `https://mcp.opensubtitles.com/mcp`.
- Uma impressão digital desconhecida devolve 0 resultados (comportamento correto).

## 8. DeepL (conector oficial)

- Ferramentas usadas: `translate-text` e `correct-text`.
- Os códigos de erro estão traduzidos em `DL_ERR`; `dlCheck` mostra o estado da ligação.
- Se o motor escolhido falhar ou devolver linhas vazias, a tradução passa para o outro (Claude via `sample`, ou DeepL), quando disponível (`engOrder`).

## 9. Testes

- Ver `tests/README.md` para a lista completa e os dados que cada teste usa.
- **Ferramentas:** Playwright (Python) com Chromium (já instalados nas sessões do Claude).
- **Preparar e correr:**
  1. `python3 tests/mktest.py` gera `site/test.html`, com o JSZip local e o gancho `window.__d`, que expõe o estado interno aos testes.
  2. `python3 -m http.server 8765 --directory site`, em segundo plano.
  3. Correr o teste pretendido, por exemplo `python3 tests/tinit.py` (arranque sem erros) ou `python3 tests/t16.py`.
- **`window.claude` simulado:**
  - `tests/t16.py` tem o `MOCK` base (DeepL e Claude), reutilizado por t17–t21 e shot;
  - `tests/t24.py` simula o OpenSubtitles com respostas na forma real do servidor;
  - `tests/t25.py` reutiliza o `t24.py` e acrescenta a capacidade `downloads` (guarda o .zip em `window.__saved`), a área de transferência e um DeepL que devolve frases em PT-PT;
  - `tests/t6.py` tem o `MOCK` antigo usado pelo t15.
- **Dados de ensaio:**
  - Os pequenos estão em `tests/media/test/`.
  - Os episódios sintéticos grandes (`tests/media/real/`, `tests/media/os_test/`) não estão versionados. Foram gerados com `tools/gen_real.py`.
  - Pode apontar-se para outra pasta com a variável `LEGENDARIO_MEDIA`.

## 10. Histórico (resumo)

- Antes da v14: leitor, formatos, edição, sincronização automática (Silero e alinhamento), verificação ao abrir a legenda, conversão de som com ffmpeg, reconhecimento de fala (Whisper) e fluxo «Legendar em PT-PT».
- v14: tradução em tempo real, legenda dupla e memória de tradução.
- v15: corretor PT-PT (Hunspell AO90) e correções finais no fluxo automático.
- v16: descodificação de som em tempo real (AC3, E-AC3, DTS, TrueHD, MP2, WMA).
- v17: OpenSubtitles pelo conector (pesquisa, lista, «Usar», modo automático, «Anular»).
- v18: «Preparar envio p/ OpenSubtitles» (ficha com os dados do formulário e .zip com a legenda e a ficha).
- v19: regras do OpenSubtitles no envio: aviso quando a legenda foi traduzida automaticamente ou por IA numa língua em que não é aceite; ficha pela ordem do formulário do opensubtitles.org; botão que abre o formulário com o IMDb e a língua; deixa de recomendar a aplicação OpenSubtitles Uploader (exige VIP).
- 2026-11-30 (sem nova versão da página): repositório tornado público, com licença MIT, `THIRD_PARTY_NOTICES.md`, `licenses/`, README público, descrição e tópicos. A verificação de chaves e tokens em todo o histórico não encontrou ocorrências.

## 11. Pendentes

- Propor ao OpenSubtitles a correção do erro n.º 4, com um pull request no repositório `opensubtitles/mcp.opensubtitles.com` (contribuição para projetos de outras pessoas, no plano do Rogério para 2028).
- Acompanhar a issue n.º 4 do OpenSubtitles. Quando estiver resolvida, confirmar a pesquisa de episódios recentes (por exemplo Chicago Fire S14E01).
- Se o OpenSubtitles retirar o `/json`, mudar o URL do conector para `/mcp`.
- Avaliar a passagem do contract 0.2.90 para a versão mais recente, com os testes.
- Os vídeos de ensaio grandes não foram guardados; para os testes que deles dependem, gerar novos com `tools/gen_real.py`.
