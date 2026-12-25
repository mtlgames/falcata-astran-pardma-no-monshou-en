"""Measure when and where each burned-in Japanese movie caption shows.

    python -X utf8 tools/caption_times.py            fill start/end/rect in script/movies.json
    python -X utf8 tools/caption_times.py --sheet    also write proof sheets to work/str/captions/

script/movies.json lists every caption with `ref`, a frame (15 fps, from 0) where it is fully visible, and `area`,
the part of the frame to look in. The caption's strokes are the near-white pixels there; a frame shows the caption
while at least half of those pixels are still light. `start`/`end` are the first and last such frame, `rect` the
strokes' bounding box in movie pixels. Decodes the 2352-byte copies in work/str (docs/re/graphics.md)."""
import argparse
import json
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "script/movies.json"
STR = ROOT / "work/str"
LIGHT = 60    # a stroke pixel still counts as shown above this share (percent) of its reference brightness


def decode(name):
    """All frames of a movie as an array (frame, y, x, rgb)."""
    path = STR / f"{name}.str"
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    w, h = (int(x) for x in probe.stdout.strip().strip(",").split(",")[:2])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:v", "-fps_mode", "passthrough",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def measure(frames, ref, area):
    """(start, end, [x, y, w, h]) of the caption that is fully visible in frame ref."""
    x, y, w, h = area
    low = frames[:, y:y + h, x:x + w].min(axis=3).astype(np.int16)
    peak = np.percentile(low[ref], 99.5)
    ink = low[ref] >= max(150, peak * 0.85)
    if ink.sum() < 40:
        raise ValueError(f"no caption at frame {ref} in {area}")
    # a stroke is lighter than what surrounds it: compare with the background a few pixels away, so that a light
    # picture behind the caption does not count as the caption
    def shown(n):
        f = low[n]
        around = np.median(f)
        bright = f[ink].astype(float).mean()
        target = low[ref][ink].astype(float).mean() - np.median(low[ref])
        return target > 0 and (bright - around) * 100 >= LIGHT * target
    start = end = ref
    while start > 0 and shown(start - 1):
        start -= 1
    while end + 1 < len(frames) and shown(end + 1):
        end += 1
    ys, xs = np.nonzero(ink)
    return start, end, [int(x + xs.min()), int(y + ys.min()), int(np.ptp(xs) + 1), int(np.ptp(ys) + 1)]


def measure_movie(name, entries, sheet):
    """measure() for every caption of one movie; with sheet, a strip of the frames around each start and end."""
    frames = decode(name)
    found = []
    for e in entries:
        start, end, rect = measure(frames, e["ref"], e["area"])
        found.append((start, end, rect))
        if sheet:
            from PIL import Image
            out = STR / "captions"
            out.mkdir(exist_ok=True)
            pick = [max(start - 1, 0), start, e["ref"], end, min(end + 1, len(frames) - 1)]
            Image.fromarray(np.hstack([frames[n] for n in pick])).save(out / f"{e['id']}.png")
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sheet", action="store_true", help="write a proof sheet per movie to work/str/captions/")
    a = ap.parse_args()
    doc = json.loads(SCRIPT.read_text(encoding="utf-8"))
    movies = {}
    for e in doc["entries"]:
        movies.setdefault(e["movie"], []).append(e)
    with ProcessPoolExecutor(max_workers=4) as pool:    # one movie per process; a decoded movie is up to 400 MB
        for name, found in zip(movies, pool.map(measure_movie, movies, movies.values(), [a.sheet] * len(movies))):
            for e, (e["start"], e["end"], e["rect"]) in zip(movies[name], found):
                print(e["id"], e["start"], e["end"], e["rect"], f"{(e['end'] - e['start'] + 1) / 15:.1f}s")
    SCRIPT.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
