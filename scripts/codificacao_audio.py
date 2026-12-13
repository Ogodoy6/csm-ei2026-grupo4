"""Codificação com perdas da voz gravada na feira: MP3 × AAC × Opus em 24, 48 e 96 kbit/s.

Uso:
    python codificacao_audio.py referencia.wav saida/

referencia.wav: trecho sem compressão (PCM, estéreo, 48 kHz). Aqui usamos 20 s da entrevista
do AulaDesk, decodificada em binaural a partir do gravador FOA (o único áudio PCM da cobertura).
Mesmo método do Lab 4: atraso do codificador compensado por correlação cruzada, banda útil pela
PSD média (limiar -60 dB do pico) e SNR de forma de onda com ganho de melhor ajuste.
"""
import csv, os, subprocess, sys, tempfile
import numpy as np
from scipy import signal
from scipy.io import wavfile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SR = 48000
CODECS = {"MP3": ("libmp3lame", "mp3"), "AAC": ("aac", "m4a"), "Opus": ("libopus", "opus")}
TAXAS = [24, 48, 96]
COR = {"MP3": "#257de0", "AAC": "#f47230", "Opus": "#00b894"}


def decodificar(arq):
    with tempfile.NamedTemporaryFile(suffix=".wav") as t:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", arq, "-ar", str(SR), "-ac", "2",
                        "-c:a", "pcm_s16le", t.name], check=True)
        _, x = wavfile.read(t.name)
    return x.astype(np.float64).mean(axis=1) / 32768


def alinhar(ref, x):
    n = min(len(ref), len(x), SR * 3)
    c = signal.correlate(x[:n], ref[:n], mode="full", method="fft")
    atraso = int(np.argmax(c) - (n - 1))
    x = x[atraso:] if atraso > 0 else np.concatenate([np.zeros(-atraso), x])
    m = min(len(ref), len(x))
    return ref[:m], x[:m], atraso


def corte_banda(x, limiar_db=-60):
    f, p = signal.welch(x, SR, nperseg=4096)
    pdb = 10 * np.log10(p + 1e-20); pdb -= pdb.max()
    acima = np.where(pdb > limiar_db)[0]
    return f[acima[-1]] if len(acima) else 0.0, f, pdb


def main(ref_wav, out):
    os.makedirs(out, exist_ok=True)
    ref = decodificar(ref_wav)
    dur = len(ref) / SR
    bytes_wav = os.path.getsize(ref_wav)
    fc_ref, f, pref = corte_banda(ref)
    esp, linhas = {"Referência": pref}, []
    for codec, (lib, ext) in CODECS.items():
        for k in TAXAS:
            arq = os.path.join(out, f"{codec.lower()}_{k}k.{ext}")
            extra = ["-application", "audio"] if codec == "Opus" else []
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", ref_wav, "-c:a", lib, "-b:a", f"{k}k",
                            *extra, arq], check=True)
            b = os.path.getsize(arq)
            x = decodificar(arq)
            a, y, atraso = alinhar(ref, x)
            g = np.dot(a, y) / np.dot(y, y)
            snr = 10 * np.log10(np.sum(a ** 2) / np.sum((a - g * y) ** 2))
            fc, _, pdb = corte_banda(y)
            esp[f"{codec} {k}"] = pdb
            linhas.append(dict(codec=codec, kbps_nominal=k, kbps_efetivo=round(b * 8 / dur / 1000, 1), bytes=b,
                               reducao_vs_wav_pct=round(100 * (1 - b / bytes_wav), 2),
                               taxa_compressao=round(bytes_wav / b, 1), banda_ate_kHz=round(float(fc) / 1000, 1),
                               snr_forma_onda_dB=round(float(snr), 1), atraso_amostras=atraso))
            print(linhas[-1], flush=True)
    with open(os.path.join(out, "metricas_audio.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
    print(f"Referência: {dur:.1f} s, {bytes_wav} bytes, banda até {fc_ref / 1000:.1f} kHz")

    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    # espectro médio por taxa
    fig, axs = plt.subplots(1, 3, figsize=(13, 3.8), sharey=True)
    for ax, k in zip(axs, TAXAS):
        ax.plot(f / 1000, esp["Referência"], color="#222", lw=1.4, label="Referência PCM")
        for c in CODECS:
            ax.plot(f / 1000, esp[f"{c} {k}"], color=COR[c], lw=1.1, label=f"{c} {k} kbit/s")
        ax.axhline(-60, color="#999", lw=.6, ls=":")
        ax.set(title=f"Espectro médio, {k} kbit/s", xlabel="Frequência (kHz)", xlim=(0, 24), ylim=(-110, 3))
        ax.legend(frameon=False, fontsize=8, loc="lower left")
    axs[0].set_ylabel("PSD relativa (dB)")
    fig.tight_layout(); fig.savefig(os.path.join(out, "audio_espectro_medio.png"), dpi=140); plt.close(fig)
    # espectrogramas a 24 kbit/s
    vers = [("Referência PCM", None)] + [(f"{c} 24 kbit/s", os.path.join(out, f"{c.lower()}_24k.{CODECS[c][1]}")) for c in CODECS]
    fig, axs = plt.subplots(1, 4, figsize=(14, 3.6), sharey=True)
    for ax, (nome, arq) in zip(axs, vers):
        x = ref if arq is None else alinhar(ref, decodificar(arq))[1]
        ff, tt, S = signal.spectrogram(x, SR, nperseg=1024, noverlap=768)
        ax.pcolormesh(tt, ff / 1000, 10 * np.log10(S + 1e-14), vmin=-120, vmax=-40, cmap="magma", shading="auto")
        ax.set(title=nome, xlabel="tempo (s)")
    axs[0].set_ylabel("kHz")
    fig.tight_layout(); fig.savefig(os.path.join(out, "audio_espectrogramas.png"), dpi=140); plt.close(fig)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
