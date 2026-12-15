#!/usr/bin/env python3
"""Compare two TTS systems on code-switched Cantonese/English text, scored by the local ASR service.

  A = macOS Sinji (zh_HK)
  B = hk-cantonese-cc0 Qwen3-TTS (qwen3-tts.cpp, Metal)

Every clip is transcribed by llama-server (Qwen3-ASR Cantonese, temperature=0) and scored.
Outputs: out/audio/*.wav, out/results.json, out/index.html
"""
import json, re, subprocess, sys, time, wave, urllib.request, uuid
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "out"
AUDIO = OUT / "audio"
TTS_CLI = ROOT / "qwen3-tts.cpp/build/qwen3-tts-cli"
TTS_MODELS = ROOT / "tts_models"
ASR_URL = "http://127.0.0.1:8180/v1/audio/transcriptions"
SINJI_RATES = [170, 140, 155, 185, 200, 160, 175, 150, 190, 165]

# (id, spoken text, reference text for scoring, English keywords, repeats)
SENTENCES = [
    ("s1", "同時用我 comment 好似無咩 mindset，唔該", "同時用我comment好似無咩mindset唔該", ["comment", "mindset"], 10),
    ("s2", "如果有 comment 我哋係咪 cancel 咗個會議先", "如果有comment我哋係咪cancel咗個會議先", ["comment", "cancel"], 5),
    ("s3", "今日我想 check 下個 list 係咪準確", "今日我想check下個list係咪準確", ["check", "list"], 5),
    ("s4", "呢個 project 嘅 deadline 係下個禮拜，記得 update 返個 schedule", "呢個project嘅deadline係下個禮拜記得update返個schedule", ["project", "deadline", "update", "schedule"], 5),
    ("s5", "歡迎進入智能客服系統", "歡迎進入智能客服系統", [], 3),
]


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def tts_sinji(text, rate, path):
    tmp = path.with_suffix(".aiff")
    run(["say", "-v", "Sinji", "-r", str(rate), "-o", str(tmp), text])
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-af", "loudnorm", "-ar", "16000", "-ac", "1", str(path)])
    tmp.unlink()


def tts_qwen(text, seed, path):
    run([str(TTS_CLI), "-m", str(TTS_MODELS), "-t", text, "-o", str(path), "-l", "zh",
         "--speaker", "hk_voice_343", "--seed", str(seed), "--max-tokens", "600"])


def asr(path):
    boundary = uuid.uuid4().hex
    data = path.read_bytes()
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"temperature\"\r\n\r\n0\r\n"
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{path.name}\"\r\n"
        f"Content-Type: audio/wav\r\n\r\n"
    ).encode() + data + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(ASR_URL, body, {"Content-Type": f"multipart/form-data; boundary={boundary}"})
    text = json.load(urllib.request.urlopen(req, timeout=120))["text"]
    return text.split("<asr_text>", 1)[-1].strip()


def norm(s):
    return re.sub(r"[\s，。,.?？!！、；;：:\"'「」]", "", s).lower()


def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def score(hyp, ref, keywords):
    h, r = norm(hyp), norm(ref)
    cer = edit_distance(h, r) / max(len(r), 1)
    hits = {k: k in h for k in keywords}
    return round(cer, 4), hits


def duration(path):
    with wave.open(str(path)) as w:
        return round(w.getnframes() / w.getframerate(), 2)


def main():
    AUDIO.mkdir(parents=True, exist_ok=True)
    results = []
    for sid, text, ref, kws, n in SENTENCES:
        runs = []
        for i in range(n):
            row = {"run": i + 1}
            for sysid in ("sinji", "qwen"):
                path = AUDIO / f"{sid}_{sysid}_{i + 1:02d}.wav"
                t0 = time.time()
                if sysid == "sinji":
                    row["sinji_rate"] = SINJI_RATES[i % len(SINJI_RATES)]
                    tts_sinji(text, row["sinji_rate"], path)
                else:
                    row["qwen_seed"] = i + 1
                    tts_qwen(text, i + 1, path)
                gen = round(time.time() - t0, 2)
                hyp = asr(path)
                cer, hits = score(hyp, ref, kws)
                row[sysid] = {"audio": f"audio/{path.name}", "asr": hyp, "cer": cer, "hits": hits,
                              "dur": duration(path), "gen_sec": gen}
            runs.append(row)
            print(sid, i + 1, "sinji:", row["sinji"]["asr"], "| qwen:", row["qwen"]["asr"], flush=True)
        results.append({"id": sid, "text": text, "ref": ref, "keywords": kws, "runs": runs})
    (OUT / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=1))
    print("saved", OUT / "results.json")


if __name__ == "__main__":
    sys.exit(main())
