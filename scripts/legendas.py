"""
Gera um rascunho de legenda .srt a partir de um vídeo, com reconhecimento de
fala automático (Whisper, via faster-whisper). O rascunho precisa de revisão
humana: nomes próprios e trechos com ruído costumam sair errados.

Uso:
    python legendas.py video.mp4 saida.srt [inicio_s]

inicio_s (opcional): segundos a pular no início, para alinhar a legenda a um
vídeo que foi cortado na edição.

Formato: no máximo 2 linhas de 42 caracteres por bloco, duração mínima de 1 s.
Requer: ffmpeg no PATH, numpy, faster-whisper.
"""
import subprocess
import sys
import textwrap

import numpy as np
from faster_whisper import WhisperModel

MAX_LINHA = 42


def carregar_audio(arquivo: str, inicio: float) -> np.ndarray:
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-ss", str(inicio), "-i", arquivo,
           "-ac", "1", "-ar", "16000", "-f", "s16le", "-"]
    pcm = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.int16).astype(np.float32) / 32768


def tempo(t: float) -> str:
    t = max(0.0, t)
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)) % 1000:03d}"


def blocos(segmentos):
    """Quebra cada frase em blocos de até 2 linhas, dividindo o tempo
    proporcionalmente ao número de caracteres."""
    saida = []
    for seg in segmentos:
        linhas = textwrap.wrap(seg.text.strip(), MAX_LINHA)
        grupos = [linhas[i:i + 2] for i in range(0, len(linhas), 2)]
        total = sum(len(" ".join(g)) for g in grupos) or 1
        t, dur = seg.start, seg.end - seg.start
        for g in grupos:
            d = dur * len(" ".join(g)) / total
            saida.append([t, t + d, "\n".join(g)])
            t += d
    for i, b in enumerate(saida):            # duração mínima de leitura
        if b[1] - b[0] < 1.0:
            prox = saida[i + 1][0] if i + 1 < len(saida) else b[0] + 1.2
            b[1] = min(b[0] + 1.2, prox)
    return saida


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    video, srt = sys.argv[1], sys.argv[2]
    inicio = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    modelo = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = modelo.transcribe(carregar_audio(video, inicio), language="pt",
                                vad_filter=True, beam_size=2)
    with open(srt, "w", encoding="utf-8") as f:
        for n, (a, b, texto) in enumerate(blocos(segs), 1):
            f.write(f"{n}\n{tempo(a)} --> {tempo(b)}\n{texto}\n\n")
    print("Legenda salva em", srt, "- revise antes de usar!")
