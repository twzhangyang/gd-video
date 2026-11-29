from gdvideo.clean import tidy_cues


def test_tidy_cues_sorts_removes_overlap_and_empty():
    cues = tidy_cues([
        {"start": 5.0, "end": 6.0, "en": "b", "zh": "乙"},
        {"start": 1.0, "end": 5.5, "en": "a", "zh": "甲"},
        {"start": 7.0, "end": 8.0, "en": "", "zh": ""},
    ])
    assert [(c["start"], c["end"], c["en"]) for c in cues] == [(1.0, 5.0, "a"), (5.0, 6.0, "b")]
