# gd-video

Pipeline that turns a Geometry Dash recording session into uploads with bilingual subtitles. Since 2026-11-29 OBS records each session once, vertical 1080×1920, with game + facecam. It becomes `video-en.mp4` (English burned in) for YouTube Shorts and TikTok (the same video), and `video-zh-en.mp4` (Chinese + English burned in) for 抖音. There is no horizontal recording and no regular YouTube video any more. Setup and usage are in `README.md`.

## Product context lives in Obsidian

This repo holds the code and the subtitle glossary. The goals, decisions and workflow live in the Obsidian vault at `~/Documents/obsidian/geometry-dash/`. Read the relevant note before changing behaviour, and update it when a decision changes:

| Note | What it holds |
|---|---|
| `Video Workflow.md` | Hub: goals, both output formats, per-video steps, topic list |
| `Recording Setup.md` | Gear, recording routine, sync and audio decisions |

`channel.md` (channel profile for `gdvideo post`) also lives in this repo. The subtitle glossary is the other exception: it lives in this repo as `glossary.md` (game terms, mishearings, zh translations, cleanup rules). `gdvideo` reads the **Levels** and **Game terms** sections at runtime as the Whisper hint; the skill uses the whole file for cleanup. When a correction will recur, add it there.

The end-to-end workflow, including the subtitle cleanup rules, is the skill at `.claude/skills/gd-video/SKILL.md` in this repo (linked from `~/.claude/skills/gd-video` so it works from any folder). Keep it in sync when commands, options or outputs change.

Follow the vault's own `CLAUDE.md` when editing notes there (wikilinks, edit in place, never touch `.obsidian/`).

## Code

- Python package in `src/gdvideo/` (module map in `README.md`) with the `gdvideo` command and subcommands `prep` (Whisper on the recording → `work/subs.raw.json`), `clean` (Claude API → `<folder>/subs.json` + `work/review.txt`), `post` (Claude API → `<folder>/post.md`, one section per platform, plus a warning when the video is over `SHORT_MAX`), `cover` (logo + title on a frame → `export/cover.jpg`), `render` (recording → `export/video-en.mp4`, `video-zh-en.mp4`, each starting with the cover for `COVER_INTRO`; plus `en/zh/bilingual.srt`), `pack` (hard links + `post.txt` from the text blocks parsed from `post.md` → `export/pack/<platform>/` for youtube, tiktok, douyin; rebuilt every run) and `all` (prep, clean, post, cover, render, pack; skips prep/clean/post/cover whose output exists). `work/` and `export/` are disposable; `subs.json` and `post.md` sit next to the recording so deleting them never loses work
- `media.recording(folder)` finds the video: the only one in the folder, any name. Older two-recording sessions still work (it takes the one with "vertical" in its name)
- The pipeline must run from the terminal without Claude Code. `clean` and `post` call the Anthropic API directly through `claude.ask_json` (`CLAUDE_MODEL`, structured output; rules in `CLEAN_PROMPT` / `POST_PROMPT`); it needs `ANTHROPIC_API_KEY`. The cleanup rules live in `CLEAN_PROMPT` and `glossary.md`, not in the skill
- Installed editable in the venv: `.venv/bin/pip install -e '.[dev]'`, run as `.venv/bin/gdvideo ...`. Dependencies are pinned in `pyproject.toml`
- FFmpeg is `ffmpeg-full` (keg-only, has libass) at `/opt/homebrew/opt/ffmpeg-full/bin/`. The regular brew `ffmpeg` has no `subtitles` filter
- Tunable layout, audio and subtitle constants are at the top of the file. Keep new settings there

## Facts that shaped the design

- 剪映 (8.3) encrypts its draft files, so the pipeline can't generate 剪映 projects. Everything renders with FFmpeg; `bilingual.srt` is the hand-off to 剪映
- All platforms are vertical short-video apps, so YouTube Shorts and TikTok share `video-en.mp4` (burned-in English reads better than CC on Shorts); 抖音 gets `video-zh-en.mp4`. Instagram was dropped (2026-11-29). Shorts stop at 3 minutes (`SHORT_MAX`); longer recordings get a warning rather than a cut, since trimming is an editing choice
- The OBS vertical layout (2026-11-29) is facecam y 0–610, game 610–1180, black below. Subtitles sit in that black band (`VERTICAL_SUB_BOTTOM*`), the cover's logo over the game and its title in the band (`COVER_LAYOUT`); retune both if the OBS layout changes
- The recording may have several audio tracks; `prep` transcribes the last one (record the mic alone there)

## Testing

`.venv/bin/pytest` covers the pure functions (no ffmpeg or API key needed). To check a layout change, render a short clip of a real session and look at frames:

```sh
.venv/bin/gdvideo render <folder> --test 20
ffmpeg -ss 4 -i <folder>/export/video-zh-en-test.mp4 -frames:v 1 /tmp/check.jpg
```

Sample sessions: `~/Downloads/GD/2026-11-29` (1080×1920, 30 fps, 1:31; subtitles from 0 s) and `2026-11-29-1` (3:58, over the Shorts limit). `2026-11-17` is an older two-recording session (still runs, uses its vertical recording); `2026-11-10` and `2026-11-15` are from removed modes and no longer run.
