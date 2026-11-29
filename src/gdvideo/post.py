"""post: Claude writes titles, descriptions and hashtags for each platform -> <folder>/post.md."""
import json
import sys

from gdvideo.claude import ask_json
from gdvideo.config import CHANNEL, SHORT_MAX, YT_MAX_TAG_CHARS, YT_MAX_TITLE
from gdvideo.media import probe, recording

_TEXT = {"type": "string"}
_LIST = {"type": "array", "items": _TEXT}


def _obj(**props):
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}


POST_SCHEMA = _obj(
    level=_TEXT,
    youtube=_obj(title=_TEXT, description=_TEXT, tags=_LIST, hashtags=_LIST),
    tiktok=_obj(caption=_TEXT, hashtags=_LIST),
    instagram=_obj(caption=_TEXT, hashtags=_LIST),
    douyin=_obj(title=_TEXT, caption=_TEXT, hashtags=_LIST),
)

POST_PROMPT = """Write the posting text for a Geometry Dash gameplay video with live commentary. It is a vertical (9:16)
short video with subtitles burned in, posted on YouTube Shorts, TikTok, Instagram Reels and 抖音 (Douyin).
Base everything on what actually happens in the transcript below; don't invent achievements.

Video length: {duration}. {level_hint}{notes}

Return:
- `level`: the Geometry Dash level name played
- `youtube` (Shorts): `title` (at most {yt_title} characters, level name included, searchable, with a hook),
  `description` (1-3 short sentences: what happens, a call to subscribe; no hashtags, those are added separately),
  `tags` (10-15 search keywords, lowercase, no #), `hashtags` (3, the first one shows above the title)
- `tiktok`: `caption` (1-2 short English sentences with a hook), `hashtags` (4-6)
- `instagram` (Reels): `caption` (1-3 short English sentences with a hook, may end with a question to get comments),
  `hashtags` (3-5; Instagram allows at most 5)
- `douyin`: `title` (short, punchy Chinese title), `caption` (1-2 casual Chinese sentences), `hashtags` (5-8, Chinese
  and English mixed, e.g. 几何冲刺, 游戏, geometrydash)
Write hashtags without the # sign. Follow the channel notes.

<channel>
{channel}
</channel>

<transcript>
{transcript}
</transcript>"""


def mmss(t):
    return f"{int(t) // 60}:{int(t) % 60:02d}"


def fit_tags(tags, limit=YT_MAX_TAG_CHARS):
    """Keep tags in order until YouTube's total length limit."""
    kept, total = [], 0
    for tag in tags:
        tag = tag.strip().lstrip("#")
        if tag and total + len(tag) + (1 if kept else 0) <= limit:
            total += len(tag) + (1 if kept else 0)
            kept.append(tag)
    return kept


def hashtags(tags, limit=None):
    tags = [t.strip().lstrip("#").replace(" ", "") for t in tags if t.strip()]
    return " ".join("#" + t for t in list(dict.fromkeys(tags))[:limit])


def length_warning(duration):
    """Shorts and Reels stop at SHORT_MAX; a longer video posts as a regular YouTube video and gets cut on Instagram."""
    if duration > SHORT_MAX:
        return (f"> ⚠ The video is {mmss(duration)}, over the {mmss(SHORT_MAX)} limit of YouTube Shorts and Instagram "
                "Reels: trim it, or it posts as a regular YouTube video and Instagram cuts it.\n\n")
    return ""


def format_post(data, duration):
    yt, tt, ig, dy = data["youtube"], data["tiktok"], data["instagram"], data["douyin"]
    return f"""# Posting: {data['level']}

{length_warning(duration)}## YouTube Shorts (video-en.mp4)

**Title**

```
{yt['title'][:YT_MAX_TITLE]}
```

**Description**

```
{yt['description'].strip()}
{hashtags(yt['hashtags'], 3)}
```

**Tags** (paste into the Tags field)

```
{", ".join(fit_tags(yt['tags']))}
```

## TikTok (video-en.mp4)

```
{tt['caption']}
{hashtags(tt['hashtags'])}
```

## Instagram (video-en.mp4)

```
{ig['caption']}
{hashtags(ig['hashtags'], 5)}
```

## 抖音 (video-zh-en.mp4)

**标题**

```
{dy['title']}
```

**描述**

```
{dy['caption']}
{hashtags(dy['hashtags'])}
```
"""


def post(folder, level=None, notes=None, force=False):
    subs_path = folder / "subs.json"
    if not subs_path.exists():
        sys.exit(f"{subs_path} not found. Run prep and clean first.")
    out = folder / "post.md"
    if out.exists() and not force:
        sys.exit(f"{out} already exists. Use --force to write a new one.")

    subs = json.loads(subs_path.read_text())
    cues = subs["cues"]
    duration = probe(recording(folder))[2]
    transcript = "\n".join(f"[{mmss(c['start'])}] {c['en'] or c['zh']}" for c in cues)
    prompt = POST_PROMPT.format(
        duration=mmss(duration),
        level_hint=f"The level is {level}. " if level else "",
        notes=f"Extra notes from the creator: {notes}" if notes else "",
        yt_title=YT_MAX_TITLE,
        channel=CHANNEL.read_text() if CHANNEL.exists() else "",
        transcript=transcript)
    data = ask_json(prompt, POST_SCHEMA, "Writing posting text")

    (folder / "work").mkdir(exist_ok=True)
    (folder / "work" / "post.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
    out.write_text(format_post(data, duration))
    print(f"Wrote {out}", file=sys.stderr)
    if duration > SHORT_MAX:
        print(length_warning(duration).strip("> \n"), file=sys.stderr)
