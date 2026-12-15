#!/usr/bin/env bash
# Synthesize the whole sentence with one voice (Sinji, zh_HK), then transcribe via the service.
# Use PLAY=1 to also play the audio, RATE=<wpm> to change speaking rate.
cd "$(dirname "$0")"
TEXT="${1:-歡迎進入智能客服系統}"
# Sinji mispronounces some English words; respell them for TTS only (not sent to ASR).
SPOKEN=$(printf '%s' "$TEXT" | sed -E 's/[Cc]omment/coment/g')
say -v Sinji -r "${RATE:-170}" -o /tmp/hk_test.aiff "$SPOKEN"
ffmpeg -y -loglevel error -i /tmp/hk_test.aiff -af loudnorm -ar 16000 -ac 1 test.wav
[ -n "$PLAY" ] && afplay test.wav
curl -s http://127.0.0.1:8180/v1/audio/transcriptions -F file=@test.wav -F temperature=0
echo
