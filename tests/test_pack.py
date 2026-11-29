import os

from gdvideo.pack import pack, parse_post_md
from gdvideo.post import format_post

DATA = {
    "level": "Electroman Adventures",
    "youtube": {"title": "Electroman Adventures guide", "description": "How to beat it.\n\nSecond paragraph.",
                "tags": ["geometry dash", "electroman"], "hashtags": ["geometrydash"]},
    "tiktok": {"caption": "Too easy?", "hashtags": ["geometrydash"]},
    "instagram": {"caption": "Could you?", "hashtags": ["gd"]},
    "douyin": {"title": "电人冒险攻略", "caption": "冲！", "hashtags": ["几何冲刺"]},
}


def session(tmp_path, *exports):
    """A session folder with the recording, post.md and the given export files (each holding its own name)."""
    (tmp_path / "2026-11-29 20-15-21.mp4").write_text("recording")
    (tmp_path / "post.md").write_text(format_post(DATA, duration=171))
    export = tmp_path / "export"
    export.mkdir()
    for name in exports:
        (export / name).write_text(name)
    return export


def test_parse_post_md_reads_format_post_output():
    sections = parse_post_md(format_post(DATA, duration=171))
    blocks = {h.split(" (")[0]: b for h, b in sections.items()}
    assert blocks["YouTube Shorts"] == ["Electroman Adventures guide",
                                        "How to beat it.\n\nSecond paragraph.\n#geometrydash",
                                        "geometry dash, electroman"]
    assert blocks["抖音"] == ["电人冒险攻略", "冲！\n#几何冲刺"]
    assert blocks["TikTok"] == ["Too easy?\n#geometrydash"]
    assert blocks["Instagram"] == ["Could you?\n#gd"]


def test_pack_links_files_writes_texts_and_reports_missing(tmp_path, capsys):
    export = session(tmp_path, "cover.jpg", "video-en.mp4")
    post_md = tmp_path / "post.md"
    post_md.write_text(post_md.read_text().replace("Too easy?", "Edited by hand"))

    pack(tmp_path)

    out = export / "pack"
    assert sorted(p.name for p in out.iterdir()) == ["douyin", "instagram", "tiktok", "youtube"]
    for name in ("youtube", "tiktok", "instagram"):
        assert sorted(p.name for p in (out / name).iterdir()) == ["cover.jpg", "post.txt", "video.mp4"]
        # the English video, hard linked (no copy)
        assert os.stat(out / name / "video.mp4").st_ino == os.stat(export / "video-en.mp4").st_ino
    assert (out / "youtube" / "post.txt").read_text() == ("[Title]\nElectroman Adventures guide\n\n"
                                                         "[Description]\nHow to beat it.\n\nSecond paragraph.\n"
                                                         "#geometrydash\n\n[Tags]\ngeometry dash, electroman\n")
    assert (out / "tiktok" / "post.txt").read_text() == "[Caption]\nEdited by hand\n#geometrydash\n"
    assert sorted(p.name for p in (out / "douyin").iterdir()) == ["cover.jpg", "post.txt"]
    err = capsys.readouterr().err
    assert "gdvideo render <folder> --only zh-en" in err


def test_pack_rebuilds_from_scratch(tmp_path):
    export = session(tmp_path, "video-en.mp4", "video-zh-en.mp4", "cover.jpg")
    pack(tmp_path)
    (export / "video-en.mp4").unlink()
    pack(tmp_path)
    assert not (export / "pack" / "tiktok" / "video.mp4").exists()
    assert (export / "pack" / "douyin" / "video.mp4").read_text() == "video-zh-en.mp4"
