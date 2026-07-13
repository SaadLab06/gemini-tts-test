"""Quick Gemini TTS test — generates out.wav from a text prompt."""
import base64
import json
import os
import sys
import wave
from urllib.request import Request, urlopen
from urllib.error import HTTPError

API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    sys.exit("Set GEMINI_API_KEY in your environment.")
MODEL = "gemini-2.5-flash-preview-tts"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

# Gemini TTS output format (fixed by the API):
SAMPLE_RATE = 24000
CHANNELS = 1
SAMPLE_WIDTH = 2  # 16-bit PCM


def synthesize(text: str, voice: str = "Charon") -> bytes:
    payload = {
        "contents": [{"parts": [{"text": text}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {"voiceName": voice}
                }
            },
        },
    }
    req = Request(
        URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": API_KEY,
        },
        method="POST",
    )
    try:
        with urlopen(req, timeout=60) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')}")

    b64 = body["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
    return base64.b64decode(b64)


def save_wav(pcm: bytes, path: str) -> None:
    with wave.open(path, "wb") as w:
        w.setnchannels(CHANNELS)
        w.setsampwidth(SAMPLE_WIDTH)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(pcm)


if __name__ == "__main__":
    args = sys.argv[1:]
    voice = "Charon"
    if args and args[0] == "--voice":
        voice = args[1]
        args = args[2:]
    text = " ".join(args) or "Say cheerfully: Have a wonderful day!"
    pcm = synthesize(text, voice=voice)
    out = "out.wav"
    save_wav(pcm, out)
    print(f"Wrote {out} ({len(pcm)} PCM bytes, {len(pcm) / (SAMPLE_RATE * SAMPLE_WIDTH):.2f}s) voice={voice}")
