"""
Encontra o deslocamento (offset) entre o áudio de um vídeo e uma gravação externa
usando correlação cruzada com ponderação de fase (GCC-PHAT).

Uso:
    python sincronia.py video.MTS gravador.WAV

Saída: quantos segundos o gravador começou antes (valor negativo) ou depois
(valor positivo) do vídeo, e a "força" do pico (pico / desvio padrão).
Um pico alto (dezenas) indica que os dois arquivos gravaram o mesmo som;
um pico baixo (< 10) indica que não há trecho em comum.

Requer: ffmpeg no PATH, numpy.
"""
import subprocess
import sys

import numpy as np

SR = 8000  # taxa de amostragem usada na análise (Hz)


def carregar(arquivo: str, canal: int = 0) -> np.ndarray:
    """Extrai um canal de áudio, em mono, a 8 kHz, com o ffmpeg."""
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-i", arquivo, "-map", "0:a:0",
           "-af", f"pan=mono|c0=c{canal}", "-ar", str(SR), "-f", "f32le", "-"]
    dados = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(dados, np.float32).astype(np.float64)


def gcc_phat(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    """Retorna (atraso de b em relação a a, em segundos; força do pico)."""
    n = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    espectro = np.fft.rfft(a, n) * np.conj(np.fft.rfft(b, n))
    espectro /= np.abs(espectro) + 1e-12          # ponderação de fase (PHAT)
    corr = np.fft.irfft(espectro, n)
    corr = np.concatenate([corr[-(len(b) - 1):], corr[:len(a)]])
    pico = int(np.argmax(corr))
    atraso = (pico - (len(b) - 1)) / SR
    return atraso, float(corr[pico] / corr.std())


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    video, gravador = sys.argv[1], sys.argv[2]
    atraso, forca = gcc_phat(carregar(video), carregar(gravador))
    print(f"offset: {atraso:+.3f} s   força do pico: {forca:.1f}")
    if forca < 10:
        print("Pico fraco: provavelmente os arquivos não foram gravados juntos.")
    elif atraso < 0:
        print(f"O gravador começou {-atraso:.2f} s ANTES do vídeo.")
    else:
        print(f"O gravador começou {atraso:.2f} s DEPOIS do vídeo.")
