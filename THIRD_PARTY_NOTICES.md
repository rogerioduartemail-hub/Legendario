# Componentes de terceiros

O código próprio do Legendário está sob a licença MIT (ver [`LICENSE`](LICENSE)). O repositório inclui também os componentes de terceiros abaixo. A licença MIT do projeto não se aplica a estes ficheiros: cada componente mantém a licença indicada.

## Componentes usados pela página

| Componente | Versão | Ficheiros | Licença | Origem |
|---|---|---|---|---|
| ffmpeg.wasm (`@ffmpeg/core`, versão de uma só thread), compilado com FFmpeg 5.1 e as bibliotecas x264, x265, libvpx, LAME, Opus, Vorbis, Theora, libass, FreeType, FriBidi, libwebp e zimg | 0.12.6 | `site/ff/ffmpeg-core.js`, `site/ff/core-gz.wasm` | GPL-2.0-or-later | [ffmpegwasm/ffmpeg.wasm](https://github.com/ffmpegwasm/ffmpeg.wasm) |
| ONNX Runtime Web | 1.17.3 | `site/asr/ort.min.js`, `site/asr/ort-wasm-simd.wasm` | MIT | [microsoft/onnxruntime](https://github.com/microsoft/onnxruntime) |
| Modelos Whisper `tiny.en` e `base.en` e respetivo tokenizador, na exportação ONNX do sherpa-onnx | — | `site/asr/tiny.*.wasm`, `site/asr/base.*.wasm`, `site/asr/tok.json` | MIT | [openai/whisper](https://github.com/openai/whisper), [k2-fsa/sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) |
| Silero VAD (modelo ONNX) | 5.x | `site/asr/silero.wasm` | MIT | [snakers4/silero-vad](https://github.com/snakers4/silero-vad) |
| hunspell-asm (Hunspell compilado para WebAssembly) | — | `site/dic/hunspell.js` | hunspell-asm: MIT; Hunspell: MPL-1.1, GPL-2.0 ou LGPL-2.1, à escolha | [kwonoj/hunspell-asm](https://github.com/kwonoj/hunspell-asm), [hunspell/hunspell](https://github.com/hunspell/hunspell) |
| Dicionário pt_PT do Projeto Natura (Universidade do Minho) | 20.10.5.1 (LibreOffice) | `site/dic/pt_PT.aff.txt`, `site/dic/pt_PT.dic.txt`, `site/dic/LEIA-ME.txt` | GPL-2.0, LGPL-2.1 ou MPL-1.1, à escolha | [natura.di.uminho.pt](http://natura.di.uminho.pt/), [LibreOffice/dictionaries](https://github.com/LibreOffice/dictionaries) |
| JSZip, que inclui o pako | 3.10.1 | `site/jszip.min.js` (só para os testes; a página carrega o JSZip do cdnjs) | MIT (o JSZip também está disponível sob GPL-3.0; aqui usa-se a MIT) | [Stuk/jszip](https://github.com/Stuk/jszip), [nodeca/pako](https://github.com/nodeca/pako) |

### Alterações feitas aos componentes

Os artifacts do Claude só aceitam certos tipos de ficheiro e têm um tamanho máximo por ficheiro. Por isso:

- **ffmpeg.wasm:** `core-gz.wasm` é o `ffmpeg-core.wasm` original comprimido com gzip; a página descomprime-o no navegador. Não há outras alterações.
- **Whisper:** a matriz de embeddings do descodificador foi quantizada para int8 (`tools/shrink.py`). Os modelos foram partidos em partes de 12 MB com a extensão `.wasm`; `site/asr/models.json` lista as partes.
- **Silero VAD:** o modelo ONNX tem a extensão `.wasm`.
- **Dicionário pt_PT:** os ficheiros `.aff` e `.dic` têm a extensão `.txt`.

### Código-fonte do componente GPL (ffmpeg.wasm)

O `@ffmpeg/core` 0.12.6 está incluído tal como foi publicado no npm; só o `.wasm` foi comprimido. O código-fonte correspondente está no repositório do ffmpeg.wasm, no commit [`e0d4c62a229ba58ea0c6e6b881e289f2fefe97c4`](https://github.com/ffmpegwasm/ffmpeg.wasm/tree/e0d4c62a229ba58ea0c6e6b881e289f2fefe97c4). Esse commit indica as versões do FFmpeg e das bibliotecas usadas na compilação.

O `package.json` desta versão indica a licença MIT. No entanto, a compilação usa `--enable-gpl` com x264 e x265, por isso o conjunto fica sob GPL-2.0-or-later. A versão mais recente do pacote (0.12.10) já indica essa licença.

## Dados de ensaio

| Ficheiro | Conteúdo | Licença |
|---|---|---|
| `tests/media/test/speech_seq3.mkv` | Imagem: padrão de teste gerado com o FFmpeg. Som: três frases do corpus LibriSpeech (gravações de teste do sherpa-onnx), repetidas três vezes. | Som: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). LibriSpeech, de Vassil Panayotov, Guoguo Chen, Daniel Povey e Sanjeev Khudanpur ([openslr.org/12](https://www.openslr.org/12)) |
| `tests/media/test/test.mkv` | Padrão de teste e tons gerados com o FFmpeg; legendas escritas para os testes. | MIT (parte do projeto) |
| `tests/media/test/*.srt` | Legendas escritas para os testes. | MIT (parte do projeto) |

## Avisos de direitos de autor (licença MIT)

- ONNX Runtime Web: Copyright (c) Microsoft Corporation.
- Whisper: Copyright (c) 2022 OpenAI
- Silero VAD: Copyright (c) 2020-present Silero Team
- hunspell-asm: Copyright (c) 2017 OJ Kwon
- JSZip: Copyright (c) 2009-2016 Stuart Knightley, David Duponchel, Franz Buchinger, António Afonso
- pako: Copyright (C) 2014-2017 by Vitaly Puzrin and Andrei Tuputcyn

Cada um destes componentes é distribuído com o respetivo aviso de direitos de autor e com o seguinte texto de licença:

```
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Textos das licenças

- GPL-2.0: [`licenses/GPL-2.0.txt`](licenses/GPL-2.0.txt)
- LGPL-2.1: [`licenses/LGPL-2.1.txt`](licenses/LGPL-2.1.txt)
- MPL-1.1: [`licenses/MPL-1.1.txt`](licenses/MPL-1.1.txt)
- CC BY 4.0: <https://creativecommons.org/licenses/by/4.0/legalcode>
