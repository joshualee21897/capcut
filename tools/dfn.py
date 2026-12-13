"""DeepFilterNet3 speech denoise (removes rustle / wind / room noise even UNDER the voice).

usage: python3 tools/dfn.py in.wav out.wav [--gain DB]
The prebuilt CLI is downloaded once into assets/bin/ (gitignored, ~36 MB).
"""
import os, subprocess, sys, tempfile, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(ROOT, 'assets', 'bin', 'deep-filter')
URL = 'https://github.com/Rikorose/DeepFilterNet/releases/download/v0.5.6/deep-filter-0.5.6-x86_64-unknown-linux-musl'


def ensure_bin():
    if not os.path.exists(BIN):
        os.makedirs(os.path.dirname(BIN), exist_ok=True)
        urllib.request.urlretrieve(URL, BIN)
        os.chmod(BIN, 0o755)
    return BIN


def denoise(src, dst, gain_db=0.0):
    """48 kHz mono in, same length out (delay compensated)."""
    with tempfile.TemporaryDirectory() as d:
        mono = os.path.join(d, 'in.wav')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-ac', '1', '-ar', '48000',
                        '-af', f'volume={gain_db}dB', mono], check=True)
        subprocess.run([ensure_bin(), '-D', '-o', os.path.join(d, 'out'), mono], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.replace(os.path.join(d, 'out', 'in.wav'), dst)


if __name__ == '__main__':
    g = float(sys.argv[sys.argv.index('--gain') + 1]) if '--gain' in sys.argv else 0.0
    denoise(sys.argv[1], sys.argv[2], g)
