import pytest

from gdvideo.media import recording


def test_recording_is_the_only_video_any_name_extension_and_case(tmp_path):
    (tmp_path / "2026-11-29 20-15-21.MP4").write_text("")
    (tmp_path / "voice.wav").write_text("")     # not a video
    (tmp_path / ".hidden.mp4").write_text("")   # hidden files are ignored
    (tmp_path / "export").mkdir()               # outputs are in subfolders
    assert recording(tmp_path).name == "2026-11-29 20-15-21.MP4"


def test_recording_picks_the_vertical_one_of_an_older_two_recording_session(tmp_path):
    (tmp_path / "2026-11-17 21-07-00.mov").write_text("")
    (tmp_path / "2026-11-17 21-07-02-vertical.mov").write_text("")
    assert recording(tmp_path).name == "2026-11-17 21-07-02-vertical.mov"


def test_recording_missing_or_ambiguous_exits(tmp_path):
    with pytest.raises(SystemExit, match="Found: none"):
        recording(tmp_path)
    (tmp_path / "a.mp4").write_text("")
    (tmp_path / "b.mp4").write_text("")
    with pytest.raises(SystemExit, match="Found: a.mp4, b.mp4"):
        recording(tmp_path)
