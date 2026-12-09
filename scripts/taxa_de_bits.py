"""
Mostra a resolução, o codec, a duração e a taxa de bits média de arquivos de vídeo.

Uso:
    python taxa_de_bits.py arquivo1.mp4 arquivo2.MTS ...

Requer: ffprobe (vem com o ffmpeg) no PATH.
"""
import json
import os
import subprocess
import sys

for arquivo in sys.argv[1:]:
    info = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_format",
         "-show_streams", "-select_streams", "v:0", arquivo],
        capture_output=True, check=True).stdout)
    v = info["streams"][0]
    dur = float(info["format"]["duration"])
    mbps = os.path.getsize(arquivo) * 8 / dur / 1e6
    print(f"{os.path.basename(arquivo):45s} {v['codec_name']:6s} "
          f"{v['width']}x{v['height']}  {dur:7.1f} s  {mbps:5.1f} Mbit/s")
