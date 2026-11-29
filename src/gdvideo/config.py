"""Tunable settings and paths. Keep new settings here."""
import os
from pathlib import Path

FFMPEG = "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"
FFPROBE = "/opt/homebrew/opt/ffmpeg-full/bin/ffprobe"
WHISPER_MODEL = "mlx-community/whisper-large-v3-turbo"

# glossary.md sits at the repo root (src/gdvideo/config.py -> parents[2]); override with GDVIDEO_GLOSSARY
GLOSSARY = Path(os.environ.get("GDVIDEO_GLOSSARY", Path(__file__).resolve().parents[2] / "glossary.md"))
GLOSSARY_TERM_SECTIONS = {"Levels", "Game terms"}

CLAUDE_MODEL = "claude-opus-5-5"
CLAUDE_EFFORT = "medium"

# Posting text (gdvideo post); channel.md sits at the repo root next to glossary.md
CHANNEL = Path(os.environ.get("GDVIDEO_CHANNEL", Path(__file__).resolve().parents[2] / "channel.md"))
YT_MAX_TITLE = 100        # YouTube title limit (characters)
YT_MAX_TAG_CHARS = 500    # YouTube limit for all tags together
SHORT_MAX = 180           # seconds; longer videos post as regular YouTube videos, and Reels stop at 3 minutes

# Cover (gdvideo cover)
ASSETS = Path(__file__).resolve().parents[2] / "assets"
COVER_LOGO = ASSETS / "logo.png"                         # "GEOMETRY DASH" logo from Canva, transparent PNG
COVER_FONT = ASSETS / "fonts" / "PermanentMarker-Regular.ttf"
EMOJI_FONT = "/System/Library/Fonts/Apple Color Emoji.ttc"
COVER_EMOJI = "🔥"
COVER_AT = 0.3            # take the frame at this fraction of the video (override with --at)
# Positions and sizes as fractions of the cover width (x, widths) or height (y, title size).
# title_y is where the title starts (smaller = higher). title_bottom only pushes it up when it would end below that
# line, keeping it above the platform UI / the 3:4 crop 抖音 and TikTok use in profile grids.
# Set for the OBS vertical layout (2026-11-29: facecam y 0-610, game 610-1180, black below): logo over the game, title
# in the black band under it, both inside the 3:4 crop of profile grids (y 240-1680)
COVER_LAYOUT = {"logo_x": 0.08, "logo_y": 0.42, "logo_w": 0.7,
                "title_x": 0.06, "title_y": 0.65, "title_w": 0.7, "title_size": 0.07, "title_bottom": 0.84}
COVER_TITLE_COLOR = "#FFE14D"     # title fill (GD yellow); any PIL color name or hex
COVER_TITLE_STROKE = "#173A5E"    # title outline, the dark blue of the logo outline
COVER_TITLE_STROKE_W = 0.10       # outline width as a fraction of the font size
COVER_TITLE_SHADOW = (0.06, 0.08)  # drop shadow offset (x, y) as a fraction of the font size; None for no shadow
COVER_TILT = 4            # degrees the logo and title are tilted (counter-clockwise)
COVER_INTRO = 0.1         # seconds the cover shows at the start of the videos, so it can be picked as the cover

# video-en.mp4 and video-zh-en.mp4 are rendered from the recording at this size
V_W, V_H = 1080, 1920
VERTICAL_BITRATE = "12M"
# Burned-in subtitles, px on the 1080x1920 frame. The apps cover roughly the bottom 300 px with their caption and
# buttons; the recording's black band below the game (y 1180-1920) is free, so subtitles sit in it above them.
VERTICAL_SUB_BOTTOM = 380     # video-zh-en (抖音): px from the bottom edge to the bottom of the subtitles
VERTICAL_SUB_BOTTOM_EN = 320  # video-en (TikTok, YouTube Shorts, Instagram): same
SUB_ZH_SIZE = 42              # Chinese line font size
SUB_EN_SIZE = 40             # English line font size
SUB_END_STRIP = "。.，,、；;：:"  # removed from the end of each subtitle line; ？！?! and … stay
SUB_FONT = "Hiragino Sans GB"  # macOS system font with a real bold; PingFang loads only as Medium in libass

# Audio of the videos: one fixed gain for the whole video to reach the loudness target
LOUDNESS = -14            # LUFS, the target for short-video apps
TRUE_PEAK = -1.5          # dBFS, peak limiter ceiling after that gain

# Subtitle cue splitting
MAX_CHARS = 50
MAX_DURATION = 4.0
PAUSE_SPLIT = 0.5

SR = 16000                # sample rate of the transcription audio
