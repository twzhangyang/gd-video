# gd-video

Turns one Geometry Dash recording session into uploads for **YouTube Shorts, TikTok, Instagram Reels and 抖音**. OBS records the session once, vertical 1080×1920, with the game and the facecam. From it the pipeline makes:

- `video-en.mp4`, English subtitles burned in → YouTube Shorts, TikTok, Instagram Reels
- `video-zh-en.mp4`, Chinese + English burned in → 抖音

It transcribes the voice locally with Whisper, has Claude clean and translate the subtitles and write the titles, captions and hashtags, makes a cover, and renders with FFmpeg.

## Requirements

- macOS on Apple Silicon (Whisper runs on MLX; encoding uses VideoToolbox)
- [Homebrew](https://brew.sh)
- Python 3.13 (`brew install python@3.13`)
- An Anthropic API key, for the subtitle cleanup and posting text steps

## Setup

### 1. Install FFmpeg

```sh
brew install ffmpeg-full
```

`ffmpeg-full` includes libass, which is needed to burn in subtitles; the regular `ffmpeg` formula doesn't have it. It's keg-only, so it doesn't replace a regular `ffmpeg`. The script calls it at `/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg`.

### 2. Create the Python environment

```sh
cd ~/Documents/gd-video
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
```

### 3. Download the Whisper model (first run only)

The first `prep` downloads `mlx-community/whisper-large-v3-turbo` (~1.6 GB) into `~/.cache/huggingface`. To do it ahead of time:

```sh
.venv/bin/python -c "from huggingface_hub import snapshot_download; snapshot_download('mlx-community/whisper-large-v3-turbo')"
```

### 4. Add an Anthropic API key

The `clean` and `post` steps call Claude through the Anthropic API. Create a key at [platform.claude.com](https://platform.claude.com) (Settings → API keys), then add it to your shell profile:

```sh
echo 'export ANTHROPIC_API_KEY="sk-ant-..."' >> ~/.zshrc
source ~/.zshrc
```

## Cover assets

`gdvideo cover` uses files in `assets/`:

- `assets/logo.png`: the "GEOMETRY DASH" logo, made in Canva and downloaded as a PNG with a transparent background. Without it the cover is made without a logo
- `assets/fonts/PermanentMarker-Regular.ttf`: the brush font for the title (Google Fonts, Apache License 2.0)

The 🔥 comes from macOS's Apple Color Emoji. Positions and sizes are in `COVER_LAYOUT` in `config.py`; the emoji and tilt are `COVER_EMOJI` and `COVER_TILT`.

## Channel profile

`channel.md` holds the channel's name, voice, hashtags to always include and a YouTube description footer. `gdvideo post` follows it, so fill it in once.

## Subtitle glossary

`glossary.md` holds game terms, known Whisper mishearings (`wrong → right`), zh translations and the cleanup rules. Bullets under **Levels** and **Game terms** are passed to Whisper as a hint; the rest is used by the cleanup step. Add a line whenever a subtitle comes out wrong, and commit it.

## Usage

Put the recording in a dated folder, straight from OBS (any name; `.mov`, `.mp4` or `.m4v`):

```
~/Downloads/GD/2026-11-29/
  2026-11-29 20-15-21.mp4      vertical recording, 1080×1920
```

The folder should hold just that one video. (Older sessions with a horizontal and a `-vertical` recording still work: the one with "vertical" in its name is used.) Then run everything with one command from the repo root:

```sh
.venv/bin/gdvideo all ~/Downloads/GD/2026-11-29
.venv/bin/gdvideo all ~/Downloads/GD/2026-11-29 --test 20    # 20 s test clips, no pack
```

It runs prep, clean, post and cover (each skipped if its output already exists, so hand edits and a cover frame you picked are kept), renders the two videos and builds `export/pack/`. Running it again after changing a setting only re-renders and re-packs. `--force` redoes prep, clean, post and the cover. At the end of the clean step it prints the subtitle lines Claude was unsure about; fix them in `subs.json` and run `render` and `pack` again. A 90-second session takes about 2 minutes.

What you get:

| | YouTube Shorts | TikTok | Instagram Reels | 抖音 |
|---|---|---|---|---|
| Video | `video-en.mp4` | `video-en.mp4` | `video-en.mp4` | `video-zh-en.mp4` |
| Subtitles | English burned in | English burned in | English burned in | Chinese + English burned in |
| Cover | `cover.jpg`, also the first 0.1 s of every video | same | same | same |
| Text (`post.md`) | title, description with 3 hashtags, tags | caption with hashtags | caption with up to 5 hashtags | title, caption with hashtags |

> Shorts and Reels stop at 3 minutes. If the recording is longer, `post` prints a warning and puts it at the top of `post.md`: trim it, or YouTube posts it as a regular video and Instagram cuts it.

The folder then looks like this. `work/` and `export/` can be deleted at any time; `subs.json` and `post.md` hold the cleaned subtitles and the posting text, so keep them unless you want fresh ones.

```
2026-11-29/
  <the recording>
  subs.json        cleaned zh/en subtitles (edit by hand if needed)
  post.md          titles, captions and hashtags for each platform (edit by hand if needed)
  work/            audio, raw transcript (subs.raw.json), review.txt, cover frame
  export/          video-en.mp4, video-zh-en.mp4, cover.jpg, en/zh/bilingual.srt
    pack/          one upload folder per platform: youtube, tiktok, instagram, douyin
```

### The steps one by one

`all` runs these in order; each can also be run on its own. Set the folder once: `F=~/Downloads/GD/2026-11-29`.

**1. `prep`: transcribe** (about 30 s)

```sh
.venv/bin/gdvideo prep $F
```

Transcribes the recording with Whisper into `work/subs.raw.json`. If it has several audio tracks, the last one is used (record the mic alone on the last track for cleaner subtitles). Use `--lang zh` to force the speech language.

**2. `clean`: clean and translate the subtitles** (about 1 min)

```sh
.venv/bin/gdvideo clean $F
```

Sends the raw cues and `glossary.md` to Claude (`claude-opus-5-5` through the Anthropic API) and writes `subs.json` with cleaned English and Chinese text. It won't overwrite an existing `subs.json` unless you pass `--force`. Unsure lines are printed and saved to `work/review.txt`. A few cents per video.

**3. `post`: posting text** (about 30 s)

```sh
.venv/bin/gdvideo post $F
```

→ `$F/post.md`, with a copy-paste block per platform: YouTube Shorts (title, description with hashtags, tags), TikTok and Instagram (caption with hashtags) and 抖音 (Chinese title, caption with hashtags). Add `--level "Name"` if the level isn't named in the commentary, or `--notes "first try at all 3 coins"` to steer it. `--force` writes a new one.

**4. `cover`: covers** (a few seconds)

```sh
.venv/bin/gdvideo cover $F
```

→ `export/cover.jpg`: a frame of the recording with the logo over the game and 🔥 + the title in the black band under it, inside the 3:4 area the apps show in profile grids. The title defaults to the level name from `post`; `--text "Clubstep Monster"` sets it, `--at 1:05` picks the moment (default: 30% into the video). The videos start with the cover, so after a new cover run `render` and `pack` again.

**5. `render`: the videos** (about 30 s each for 90 s)

```sh
.venv/bin/gdvideo render $F
```

→ `export/video-en.mp4` and `export/video-zh-en.mp4`: the cover for 0.1 s (`COVER_INTRO`, so it can be picked as the cover in the apps), then the recording with the subtitles burned in and its loudness set to −14 LUFS. Also writes `en.srt`, `zh.srt` and `bilingual.srt` (`bilingual.srt` is for 剪映). `--only en|zh-en` renders one; `--test 20` renders the first 20 s to `video-<name>-test.mp4` and leaves the full videos alone.

**6. `pack`: upload folders**

```sh
.venv/bin/gdvideo pack $F --open
```

→ `export/pack/youtube/`, `tiktok/`, `instagram/` (`video-en.mp4` as `video.mp4`, `cover.jpg`) and `douyin/` (`video-zh-en.mp4`), each with `post.txt` (that platform's text from `post.md`). Files are hard links, so they take no extra disk space. It reads `post.md`, so edit that file (not `post.txt`) and run `pack` again; the pack folder is rebuilt every time. Missing files are listed with the command that makes them. `--open` opens the folder in Finder.

## With Claude Code

Optional: the same flow is also the `gd-video` skill in this repo (`.claude/skills/gd-video/SKILL.md`). It works when Claude Code runs in this repo. To use it from any folder (e.g. the Obsidian vault), link it at user level once:

```sh
ln -s ~/Documents/gd-video/.claude/skills/gd-video ~/.claude/skills/gd-video
```

Then run:

```
/gd-video ~/Downloads/GD/2026-11-29
```

## Tuning

Constants in `src/gdvideo/config.py`:

- Subtitles: `VERTICAL_SUB_BOTTOM` (`video-zh-en`) and `VERTICAL_SUB_BOTTOM_EN` (`video-en`) are the px from the bottom edge of the 1080×1920 frame to the bottom of the subtitles; `SUB_ZH_SIZE` and `SUB_EN_SIZE` are the font sizes. They are set for the current OBS layout (facecam y 0–610, game 610–1180, black below), so the subtitles sit in the black band under the game, above the apps' own caption and buttons. Change them if the OBS layout changes
- Covers: `COVER_LAYOUT`, `COVER_EMOJI`, `COVER_TILT`, `COVER_AT`
- Audio: `LOUDNESS`, `TRUE_PEAK`; video: `VERTICAL_BITRATE`; `SHORT_MAX` (the Shorts/Reels length limit)
- `CLAUDE_MODEL`, `WHISPER_MODEL` and the cue splitting (`MAX_CHARS`, `MAX_DURATION`, `PAUSE_SPLIT`)

The subtitle style is in `write_ass` in `src/gdvideo/subtitles.py`.

## Development

The code is a standard Python package in `src/gdvideo/`, installed in editable mode, so code changes take effect immediately:

| Module | What it does |
|---|---|
| `cli.py` | Command line (`gdvideo all/prep/clean/post/cover/render/pack`) |
| `config.py` | All tunable settings and paths |
| `transcribe.py` | `prep`: Whisper → raw cues |
| `clean.py` | `clean`: Claude API → `subs.json` |
| `post.py` | `post`: Claude API → `post.md` (titles, captions, hashtags; the 3-minute warning) |
| `claude.py` | Shared Claude API call with structured output and error handling |
| `cover.py` | `cover`: the cover with logo, emoji and title (Pillow) |
| `render.py` | `render`: the en and zh-en videos (cover intro + burned subtitles) and the SRT files |
| `pack.py` | `pack`: per-platform upload folders from `export/` and `post.md` |
| `subtitles.py` | SRT and ASS writers |
| `media.py` | Finding the recording, ffmpeg / ffprobe helpers |

Run the tests with `.venv/bin/pytest`. They cover the pure functions (finding the recording, subtitle files, cue splitting, glossary parsing, cue tidying, posting text, covers, packing) and need neither ffmpeg nor an API key.
