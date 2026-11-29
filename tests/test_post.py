from gdvideo.post import fit_tags, format_post, hashtags

def test_fit_tags_respects_total_length():
    tags = ["geometry dash", "#electroman adventures", "x" * 480]
    assert fit_tags(tags) == ["geometry dash", "electroman adventures"]


def test_hashtags_dedupes_strips_and_limits():
    assert hashtags(["#geometrydash", "geometry dash", "geometrydash", "gd"], limit=2) == "#geometrydash #gd"


DATA = {
    "level": "Electroman Adventures",
    "youtube": {"title": "Electroman Adventures guide", "description": "How to beat it.",
                "tags": ["geometry dash"], "hashtags": ["geometrydash", "gd", "shorts", "extra"]},
    "tiktok": {"caption": "Too easy?", "hashtags": ["geometrydash"]},
    "instagram": {"caption": "Could you beat it?", "hashtags": ["a", "b", "c", "d", "e", "f"]},
    "douyin": {"title": "电人冒险攻略", "caption": "冲！", "hashtags": ["几何冲刺"]},
}


def test_format_post_includes_every_platform():
    text = format_post(DATA, duration=91)
    for heading in ("## YouTube Shorts (video-en.mp4)", "## TikTok (video-en.mp4)", "## Instagram (video-en.mp4)",
                    "## 抖音 (video-zh-en.mp4)"):
        assert heading in text
    assert "How to beat it.\n#geometrydash #gd #shorts\n" in text   # 3 hashtags on YouTube
    assert "Could you beat it?\n#a #b #c #d #e\n" in text           # at most 5 on Instagram
    assert "冲！\n#几何冲刺" in text
    assert "⚠" not in text


def test_format_post_warns_when_too_long_for_shorts_and_reels():
    assert "⚠ The video is 3:58, over the 3:00 limit" in format_post(DATA, duration=238)
