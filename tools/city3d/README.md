# Build a City From Scratch: 3D episode tools

Flat-shaded 3D engine (cairo), the valley/village world, Gemini voices, alignment, sound mix and render tools for the
"Build a City From Scratch" long-form series (1920x1080, 30 fps).

| file | what it does |
|---|---|
| `engine.py` | camera, faces, primitives, painter's-algorithm renderer, 2D helpers, voice timeline, subtitles, parallel ffmpeg render |
| `world.py` | terrain, river, sky, forest, villagers, brick village, fields, mill, stone bridge (Day 4), market square (Day 5) |
| `cta.py` | end vote card (A or B), share / like-subscribe buttons, comments panel (placeholder examples only), icons |
| `tts.py` | Gemini TTS (Charon narrator + host, Zephyr child). `batch` mode records many lines per request (free tier = 10 requests/day) |
| `align.py` | trims each line, word timestamps with faster-whisper, flags misheard / clipped lines, `provisional` timings |
| `mixer.py` | voices on the timeline + ducked music bed + synthesized SFX -> `mix.wav` |
| `finalize.py` | joins rendered parts + mix, then transcribes the final video and reports the word match |
| `dayN/` | one folder per episode: `script.py`, `dayN.py` (scenes), `mix.py`, `thumb.py` |

## Making an episode (example: Day 6)
Requires `GEMINI_API_KEY`, `pip install pycairo faster-whisper pillow numpy`, ffmpeg, and the fonts *Luckiest Guy* + *Fredoka* in `~/.fonts`.
```bash
W=/path/to/workdir/day6; mkdir -p $W/audio && cd $W
python3 tools/city3d/tts.py batch tools/city3d/day6 $W/audio 0,1,2,...      # voices
python3 tools/city3d/align.py tools/city3d/day6 $W/audio                     # trim + align + check
AUDIO=$W/audio python3 tools/city3d/day6/day6.py stills all 0.6               # preview sheets
AUDIO=$W/audio python3 tools/city3d/day6/mix.py                               # mix.wav
AUDIO=$W/audio python3 tools/city3d/day6/day6.py render                       # clips/part*.mp4
python3 tools/city3d/finalize.py tools/city3d/day6 build-a-city-day-6.mp4     # final video + word check
AUDIO=$W/audio python3 tools/city3d/day6/thumb.py $W                          # 1280x720 thumbnail
```
Rules for the series: never invent commenter names (use "YOUR NAME?" tags and "Your name / Your friend" placeholders labelled
"examples"); the bridge plaque stays "NAME THIS BRIDGE?" until real suggestions come in.

## Free voices: Kokoro (no API key, no daily limit)
`pip install kokoro-onnx soundfile` once per container, then `python3 kokoro_tts.py <episode_dir> <out_audio_dir> [idx,...]`.
This writes the same `lineNN.wav` files as `tts.py`, so align/mix/render work unchanged. Default voices: narrator/host `am_michael`, child `af_bella` (pitched up). Override with `KOKORO_N`, `KOKORO_J`, `KOKORO_M`.
