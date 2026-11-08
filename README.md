# Legendário

Leitor de vídeo com legendas, tradução automática para português de Portugal e ferramentas de edição de legendas. É um projeto pessoal do Rogério Duarte, desenvolvido com o Claude.

- **Abrir o Legendário:** https://claude.ai/artifact/EpJFHoSXhjUh9hk97vVPx6 (versão 19).
- **Repositório:** privado. Guarda o código da página, os testes e o resumo técnico do projeto.
- **Página Notion do projeto:** https://app.notion.com/p/4124d6df0365815b8c14c3388697e13d (resumo, estado e pendentes).

## Retomar o trabalho numa conversa futura com o Claude

Peça, por exemplo: «Abre o repositório Legendario e continua o trabalho no Legendário.»

O Claude lê o ficheiro `CLAUDE.md`, que contém:
- como a página está construída;
- os conectores usados (DeepL e OpenSubtitles);
- as regras de segurança;
- como testar e publicar;
- os assuntos pendentes.

## O que faz

- Reproduz vídeo com legendas (SRT, VTT, ASS, SUB, SBV, TXT), incluindo formatos de som que o navegador não suporta, como AC3, DTS e TrueHD.
- «Legendar em PT-PT» num só passo:
  - procura a legenda no OpenSubtitles, usa a legenda incorporada no filme ou transcreve o som;
  - traduz com o DeepL ou o Claude;
  - acerta os tempos;
  - corrige a ortografia (Acordo Ortográfico de 1990).
- Tradução em tempo real, com legenda dupla e memória de tradução.
- Sincronização automática e manual, verificação de legibilidade e corretor PT-PT palavra a palavra.
- Preparação do envio de legendas para o OpenSubtitles: ficha com os dados do formulário do opensubtitles.org e legenda pronta a enviar. O envio é feito com a conta do utilizador. O OpenSubtitles não aceita legendas em português traduzidas automaticamente ou por IA.

## Conectores necessários (claude.ai › Definições › Conectores)

- **DeepL:** conector oficial, com início de sessão na conta DeepL.
- **OpenSubtitles:** conector personalizado com o endereço `https://mcp.opensubtitles.com/json` e o cabeçalho `Api-Key`.
  - A chave fica só no conector; nunca neste repositório.
  - Se o endereço deixar de funcionar, use `https://mcp.opensubtitles.com/mcp`.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `site/` | A página publicada e os ficheiros de apoio (reconhecimento de fala, dicionário, ffmpeg) |
| `tests/` | Testes automáticos e dados de ensaio pequenos |
| `tools/` | Scripts auxiliares usados no desenvolvimento |
| `docs/` | Relatório de erro enviado ao OpenSubtitles |
