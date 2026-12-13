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
| 2 | AulaDesk – entrevista (arquivo `DrenIT - Entrevista`) | 1:16 | Câmera + gravador | [assistir](https://drive.google.com/file/d/1EtRSnFqEx0TQ_1FfcHBzW3z5loHNRkog/view) |
| 3 | Ambiente da feira | 0:53 | Câmera | [assistir](https://drive.google.com/file/d/1HYIqDWyVZRVlhqzmNqJvoAZh5hS84s4Y/view) |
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

## Estrutura do repositório

```
legendas/   arquivos .srt revisados dos 8 vídeos
scripts/    sincronia.py · legendas.py · taxa_de_bits.py
```

Os vídeos não ficam no repositório por causa do limite de tamanho do GitHub. Eles estão no Google Drive, em versão 720p (H.264, CRF 25) para assistir online; os links estão na tabela da seção 2.
