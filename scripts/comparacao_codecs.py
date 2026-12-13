"""Comparação de codecs de vídeo: H.264, H.265 e AV1 sobre o mesmo trecho da feira.

Uso:
    python comparacao_codecs.py ref.y4m saida/

ref.y4m: trecho sem compressão (YUV 4:2:0) usado como referência.
Para cada codec e cada valor de CRF, o script codifica o trecho, mede a taxa de bits
e compara cada quadro decodificado com a referência (PSNR-Y e SSIM, via ffmpeg).
No fim calcula o BD-rate (Bjøntegaard) de H.265 e AV1 em relação ao H.264.
"""
import csv, json, os, re, subprocess, sys, time
import numpy as np

CODECS = {
    "H.264 (x264)": dict(args=["-c:v", "libx264", "-preset", "medium"], crfs=[18, 23, 28, 33, 38], ext="mp4"),
    "H.265 (x265)": dict(args=["-c:v", "libx265", "-preset", "medium", "-x265-params", "log-level=error"], crfs=[20, 25, 30, 35, 40], ext="mp4"),
    "AV1 (SVT-AV1)": dict(args=["-c:v", "libsvtav1", "-preset", "8"], crfs=[25, 33, 41, 49, 57], ext="mp4"),
}


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True)


def duracao(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).stdout
    return float(out)


def medir(ref, enc):
    """PSNR (canal Y) e SSIM médios do vídeo decodificado contra a referência."""
    log = run(["ffmpeg", "-nostdin", "-i", enc, "-i", ref, "-lavfi",
               "[0:v][1:v]psnr;[0:v][1:v]ssim", "-f", "null", "-"]).stderr
    psnr_y = float(re.search(r"PSNR y:([\d.]+)", log).group(1))
    ssim = float(re.search(r"SSIM .*All:([\d.]+)", log).group(1))
    return psnr_y, ssim


def bd_rate(r1, d1, r2, d2):
    """BD-rate (%): variação média de taxa do codec 2 contra o 1 para a mesma qualidade."""
    l1, l2 = np.log(r1), np.log(r2)
    p1, p2 = np.polyfit(d1, l1, 3), np.polyfit(d2, l2, 3)
    lo, hi = max(min(d1), min(d2)), min(max(d1), max(d2))
    i1 = np.polyval(np.polyint(p1), hi) - np.polyval(np.polyint(p1), lo)
    i2 = np.polyval(np.polyint(p2), hi) - np.polyval(np.polyint(p2), lo)
    return (np.exp((i2 - i1) / (hi - lo)) - 1) * 100


def main(ref, outdir):
    os.makedirs(outdir, exist_ok=True)
    dur = duracao(ref)
    linhas = []
    for nome, c in CODECS.items():
        for crf in c["crfs"]:
            enc = os.path.join(outdir, f"{nome.split()[0].replace('.', '')}_crf{crf}.{c['ext']}")
            t0 = time.time()
            run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", ref, *c["args"], "-crf", str(crf),
                 "-pix_fmt", "yuv420p", "-an", enc])
            tempo = time.time() - t0
            kbps = os.path.getsize(enc) * 8 / dur / 1000
            psnr_y, ssim = medir(ref, enc)
            linhas.append(dict(codec=nome, crf=crf, kbps=round(kbps, 1), psnr_y=round(psnr_y, 2),
                               ssim=round(ssim, 4), tempo_s=round(tempo, 1), arquivo=os.path.basename(enc)))
            print(linhas[-1], flush=True)
    with open(os.path.join(outdir, "resultados.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]))
        w.writeheader(); w.writerows(linhas)
    base = [l for l in linhas if l["codec"].startswith("H.264")]
    bd = {}
    for nome in list(CODECS)[1:]:
        o = [l for l in linhas if l["codec"] == nome]
        bd[nome] = round(float(bd_rate(np.array([l["kbps"] for l in base]), np.array([l["psnr_y"] for l in base]),
                                 np.array([l["kbps"] for l in o]), np.array([l["psnr_y"] for l in o]))), 1)
    json.dump(bd, open(os.path.join(outdir, "bd_rate.json"), "w"), ensure_ascii=False, indent=1)
    print("BD-rate vs H.264 (PSNR-Y):", bd)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
