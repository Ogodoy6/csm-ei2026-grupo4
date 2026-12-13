# Cobertura Multimídia da Feira EI2026 — Grupo 4 (NA2)

Produção Final da disciplina **ESFI001 – Codificação de Sinais Multimídia** (UFABC, 2026.3), prof. Celso Kurashima.

**Integrantes:**

| Nome | RA |
|---|---|
| Samuel Batista da Silva | 11202421123 |
| Guilherme Godoy de Genaro | 11202322275 |
| Giovanna Seminatti Olmos | 11202322274 |
| Murilo Fukushima Rodrigues | 11202420717 |
| Samuel Carvalho Tiburcio | 11202420376 |
| Rodrigo Bomfim Carvalho de Almeida | 11202230253 |

**Relatório em página web (Google Sites):** https://sites.google.com/view/csm20263grupo4na2

**Vídeos legendados (pasta no Google Drive):** https://drive.google.com/drive/folders/1ARiAL4KkUudnS12mbFDPGwJtyM6TXvD9

**Resultados experimentais (GitHub Pages):** https://ogodoy6.github.io/csm-ei2026-grupo4/

**Apresentação em slides:** https://claude.ai/artifact/UMxV7CduAg1uaZoXzUQCzc

---

## 1. Objetivo

Cobrir em vídeo e áudio a **Feira de Inovação da Engenharia (EI2026)**, em 08/12/2026, no horário da turma NA2 (21h–23h), conforme o roteiro de planejamento de captação:

- 3 apresentações completas de estandes, com autorização de expositores e avaliadores;
- entrevistas com expositores, visitantes e professores;
- imagens de ambiente da feira;
- captação de áudio espacial com o gravador FOA (ambissônico de 1ª ordem, 4 canais).

## 2. Vídeos editados

| # | Vídeo | Duração | Origem | Link |
|---|-------|---------|--------|------|
| 1 | Color Cap – apresentação | 3:24 | Câmera | [assistir](https://drive.google.com/file/d/1bJEZXeeVKmlnUjVr3drJnscGybyt93ye/view) |
| 2 | AulaDesk – entrevista | 1:16 | Câmera + gravador | [assistir](https://drive.google.com/file/d/1ATqIeURZXOtH5apllQvKGq1vGT9fB0b3/view) |
| 3 | Ambiente da feira | 0:53 | Câmera | [assistir](https://drive.google.com/file/d/1kp_NIYGA1JoL0E5eHEWuOQ6XTr8-xB_Q/view) |
| 4 | Entrevista com visitante (Manoela) | 1:19 | Celular | [assistir](https://drive.google.com/file/d/12QCxrqptn0jIKqtbAD7_t6Z7gR6sfaYG/view) |
| 5 | Entrevista com o prof. Francisco Comarú | 2:15 | Celular | [assistir](https://drive.google.com/file/d/142FtW-m5ljeGU3jr0KM2g0Hj4CVS6hVO/view) |
| 6 | Segurança do trabalho com IA (Kaique) | 1:13 | Celular | [assistir](https://drive.google.com/file/d/1yxGpEZv8Yvy0d2Md1QBqVwBVUe17lxIz/view) |
| 7 | LactiSense – estande 05 | 1:02 | Celular | [assistir](https://drive.google.com/file/d/1jVznmBRBPUV4RwO1o-5Qx5iQEcCrCWe2/view) |
| 8 | Achei – apresentação | 3:13 | Celular | [assistir](https://drive.google.com/file/d/1r7rTD5I_A3y4rL81JSpJOzaqLwfwUKlx/view) |

Total: **8 vídeos, ≈ 14,5 minutos**, todos legendados. Os arquivos `.srt` estão em [`legendas/`](legendas/).

## 3. Material bruto

| Fonte | Arquivos | Formato | Duração |
|-------|----------|---------|---------|
| Câmera | 3 (`00036`, `00038`, `00039`) | AVCHD `.MTS`, H.264, 1440×1080 entrelaçado, ~9,7 Mbit/s | ≈ 6 min |
| Gravador FOA | 4 (`180128_016/017/019/021`) | WAV, 4 canais, 48 kHz | ≈ 6,5 min |
| Celulares | 5 | MP4 recebido pelo WhatsApp, H.264, 1246×576, ~1,5 Mbit/s | ≈ 9 min |

## 4. Identificação e sincronia do áudio do gravador

O relógio do gravador estava desacertado (arquivos datados de 2018), então não dava para saber pela data qual WAV pertencia a qual vídeo. Comparamos o áudio de cada vídeo com cada WAV por **correlação cruzada com ponderação de fase (GCC-PHAT)** — script [`scripts/sincronia.py`](scripts/sincronia.py):

```
$ python scripts/sincronia.py 00038.MTS 180128_021.WAV
offset: -12.776 s   força do pico: 25.7
O gravador começou 12.78 s ANTES do vídeo.
```

- Só o par **`00038` (AulaDesk) ↔ `180128_021`** teve pico forte; os demais não tinham trecho em comum. Nesses vídeos usamos o áudio da própria câmera, e o `180128_017` (13 s, início falso) foi descartado.
- O *Auto Sync Audio → Based on Waveform* do DaVinci Resolve **não encontrou o par** (ruído alto da feira). A sincronia foi feita manualmente: ponto de entrada do WAV em 12,78 s × 29,97 quadros/s = **383 quadros (12 s 23 f)**.
- Conferência no arquivo exportado: diferença de **3 ms** entre o áudio do gravador e o da câmera.
- Do WAV ambissônico usamos o primeiro par de canais; os demais foram silenciados para evitar cancelamento de fase ao somar canais W/X/Y/Z.

## 5. Edição no DaVinci Resolve 21 (versão gratuita)

1. Projeto em 1920×1080 a 29,97 quadros/s; uma timeline por vídeo (8 no total).
2. Cortes de início, fim e trechos inutilizáveis (câmera tremida, rosto desfocado colado na lente, boné tapando a câmera).
3. Transições *cross dissolve* entre os cortes do vídeo de ambiente.
4. **Normalização de loudness** pelo padrão **ITU-R BS.1770-4**: −14 LUFS nas falas e −16 LUFS no ambiente, *true peak* de −2 dBTP.
5. Legendas importadas como trilha de legenda (`.srt`) e gravadas na imagem na exportação.
6. Exportação em MP4 / H.264, 1080p.

## 6. Codificação e taxa de bits (ligação com o Lab 7)

Medido com [`scripts/taxa_de_bits.py`](scripts/taxa_de_bits.py):

| Arquivo | Codificação | Taxa de bits |
|---------|-------------|--------------|
| Original da câmera (`00038.MTS`) | H.264 AVCHD, 1440×1080i | 9,7 Mbit/s |
| Exportado do DaVinci, qualidade “Best” | H.264, 1920×1080 | 32,7 Mbit/s |
| Trecho recodificado (ffmpeg, CRF 22) | H.264, 1920×1080 | 4,8 Mbit/s |
| Vídeo recebido pelo WhatsApp | H.264, 1246×576 | 1,5 Mbit/s |

Exportar com taxa acima da do original não recupera qualidade: só aumenta o arquivo (3,4× o original). Com controle por qualidade constante (CRF), o mesmo conteúdo ficou cerca de 7× menor que a exportação do DaVinci, sem diferença visível. Já o WhatsApp reduz resolução e taxa, o que explica a menor nitidez dos vídeos de celular.

## 7. Legendas e acessibilidade

1. Transcrição automática em português com o modelo **Whisper small** (faster-whisper, int8) — [`scripts/legendas.py`](scripts/legendas.py).
2. **Revisão manual** de todo o texto: nomes próprios (AulaDesk, LactiSense, Achei, Color Cap, Reviravolta) e erros de reconhecimento (ex.: “Inacela de Aula” → “na sala de aula”).
3. Trechos que não puderam ser entendidos foram marcados como **[trecho pouco audível]**, em vez de inventar a fala.
4. Formatação: até 2 linhas de 42 caracteres por bloco, duração mínima de 1 s — **252 blocos** no total.
5. Entrega em dois formatos: legenda gravada na imagem e arquivo `.srt` (pode ser ligado/desligado no YouTube ou em players).

## 8. Dificuldades e aprendizados

- **O áudio decide o vídeo:** no Color Cap, o som veio do microfone da câmera, longe do expositor, e parte da fala ficou pouco audível.
- **Organizar na hora da captação:** relógios acertados e uma claquete (palma na frente da câmera e do gravador) teriam tornado a sincronia imediata.
- **Qualidade não é taxa de bits:** o codec e o modo de controle de taxa importam mais que o número de Mbit/s.
- **Acessibilidade dá trabalho:** a transcrição automática acelera, mas só a revisão humana deixa a legenda confiável.

## 9. Resultados experimentais

Página completa, com tabelas, figuras e áudios para ouvir: **https://ogodoy6.github.io/csm-ei2026-grupo4/** (código em [`docs/`](docs/)).

### 9.1 Loudness dos vídeos entregues

Medição com `ffmpeg -af ebur128=peak=true` em cada vídeo final ([`experimento/loudness_entregas.csv`](experimento/loudness_entregas.csv)). A primeira medição revelou dois erros de exportação: o vídeo de **ambiente estava mudo** (−91 dB) e a entrevista do **AulaDesk estava em −17,6 LUFS**. Os dois foram refeitos; agora os oito vídeos estão a no máximo 0,2 LU do alvo (−14 LUFS nas falas, −16 LUFS no ambiente), com pico verdadeiro entre −1,1 e −2,9 dBTP.

### 9.2 Áudio espacial (FOA) na entrevista do AulaDesk

Direção de chegada pelo vetor intensidade (200 Hz–4 kHz) e decodificação binaural com HRTF KEMAR, como no Lab 6 ([`scripts/foa_doa.py`](scripts/foa_doa.py), [`scripts/foa_render.py`](scripts/foa_render.py)).

![Direção de chegada FOA](docs/fig/foa_auladesk_doa.png)

- O entrevistador aparece atrás do gravador (≈ 170°) e o expositor à frente-direita (**−32°**).
- Girando o campo em 90°, 180° e 270°, o pico andou 89°, 90° e 90°, e a diferença de nível binaural L−R trocou de sinal com o lado da fonte (−4,1 / +4,9 / +4,0 / −5,2 dB).

### 9.3 Codificação de áudio com perdas: MP3 × AAC × Opus

20 s de voz da feira (PCM 48 kHz) em 24, 48 e 96 kbit/s ([`scripts/codificacao_audio.py`](scripts/codificacao_audio.py), [`experimento/metricas_audio.csv`](experimento/metricas_audio.csv)).

| Codec a 24 kbit/s | Taxa efetiva | Tamanho | Banda até | SNR de forma de onda |
|---|---:|---:|---:|---:|
| MP3 | 32,2 kbit/s (mínimo do LAME) | 80 397 B | 4,7 kHz | 10,7 dB |
| AAC | 25,8 kbit/s | 64 466 B | 3,3 kHz | 4,8 dB |
| Opus | 26,2 kbit/s | 65 596 B | 15,7 kHz | 4,8 dB |

![Espectrogramas a 24 kbit/s](docs/fig/audio_espectrogramas.png)

No mesmo tamanho de arquivo, o Opus mantém a banda da voz até ~15,6 kHz, enquanto MP3 e AAC cortam acima de 4,7 e 3,3 kHz. Como no Lab 4, a SNR de forma de onda não acompanha a qualidade percebida.

### 9.4 Codificação de vídeo: H.264 × H.265 × AV1

Para medir na prática o ganho dos codecs mais novos, codificamos **o mesmo trecho de 8 s da apresentação do Color Cap** (1280×720, sem compressão como referência) com três codecs, variando o CRF, e medimos a taxa de bits e a qualidade objetiva (**PSNR do canal Y** e **SSIM**) contra o original — script [`scripts/comparacao_codecs.py`](scripts/comparacao_codecs.py), resultados em [`experimento/`](experimento/).

![Curvas taxa-distorção](docs/fig/curvas_rd.png)

| Codec | Taxa de bits | PSNR-Y | SSIM | Tempo de codificação |
|-------|-------------:|-------:|-----:|---------------------:|
| H.264 (x264, CRF 33) | 373 kbit/s | 37,5 dB | 0,968 | 2,1 s |
| H.265 (x265, CRF 30) | 355 kbit/s | 40,0 dB | 0,975 | 8,6 s |
| AV1 (SVT-AV1, CRF 49) | 276 kbit/s | 40,6 dB | 0,977 | 7,6 s |

- **BD-rate em relação ao H.264 (PSNR-Y):** H.265 **−50,4%** e AV1 **−66,4%** — ou seja, para a mesma qualidade, o H.265 precisou de cerca de metade dos bits e o AV1 de cerca de um terço.
- Na mesma faixa de ~360 kbit/s, o H.265 ganhou **+2,5 dB** de PSNR sobre o H.264; o AV1 foi ainda melhor gastando 26% menos bits.
- O preço é a complexidade: com o mesmo preset (*medium*), o x265 levou de 3 a 5 vezes mais tempo que o x264 para codificar o mesmo trecho.
- Por que entregamos em H.264 mesmo assim? Compatibilidade: é o único dos três que toca em praticamente qualquer navegador, celular e TV sem conversão.

![Comparação visual em ~300 kbit/s](docs/fig/comparacao_visual.png)

## Estrutura do repositório

```
legendas/   arquivos .srt revisados dos 8 vídeos
docs/       página de resultados (GitHub Pages): index.html, fig/, media/
scripts/    sincronia.py · legendas.py · taxa_de_bits.py · comparacao_codecs.py
            codificacao_audio.py · foa_doa.py · foa_render.py
experimento/ dados dos experimentos (.csv, .json) e figuras do vídeo
```

Os vídeos não ficam no repositório por causa do limite de tamanho do GitHub. Eles estão no Google Drive, em versão 720p (H.264, CRF 25) para assistir online; os links estão na tabela da seção 2.
