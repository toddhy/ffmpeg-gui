import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from video_clipper_gui import ClipRequest, PlayerState, VideoClipperGUI


def test_time_to_seconds():
    assert VideoClipperGUI._time_to_seconds("01:02:03.500") == 3723.5
    assert VideoClipperGUI._time_to_seconds("02:30") == 150.0
    assert VideoClipperGUI._time_to_seconds("45.25") == 45.25
    assert VideoClipperGUI._time_to_seconds("") == 0.0
    assert VideoClipperGUI._time_to_seconds("invalid") == 0.0


def test_seconds_to_time():
    assert VideoClipperGUI._seconds_to_time(0) == "00:00:00"
    assert VideoClipperGUI._seconds_to_time(3723) == "01:02:03"
    assert VideoClipperGUI._seconds_to_time(3723.5) == "01:02:03.500"
    assert VideoClipperGUI._seconds_to_time(5.0, force_subseconds=True) == "00:00:05.000"
    assert VideoClipperGUI._seconds_to_time(-10) == "00:00:00"


def test_validate_time():
    gui = object.__new__(VideoClipperGUI)
    assert gui.validate_time("00:01:30") is True
    assert gui.validate_time("00:01:30.250") is True
    assert gui.validate_time("05:45") is True
    assert gui.validate_time("12.5") is True
    assert gui.validate_time("00:60:00") is False
    assert gui.validate_time("00:00:60") is False
    assert gui.validate_time("abc") is False


def test_paths_match(tmp_path):
    target = tmp_path / "clip.mp4"
    target.write_bytes(b"")
    same = str(tmp_path / "." / "clip.mp4")
    other = str(tmp_path / "other.mp4")
    assert VideoClipperGUI.paths_match(str(target), same) is True
    assert VideoClipperGUI.paths_match(str(target), other) is False
    assert VideoClipperGUI.paths_match("", str(target)) is False


def test_output_matches_format():
    assert VideoClipperGUI.output_matches_format("clip.gif", "GIF") is True
    assert VideoClipperGUI.output_matches_format("clip.mp4", "GIF") is False
    assert VideoClipperGUI.output_matches_format("clip.mp4", "MP4") is True
    assert VideoClipperGUI.output_matches_format("clip.gif", "MP4") is False


def test_clip_request_and_duration_math():
    start = "00:00:10.500"
    end = "00:00:25.000"
    duration = VideoClipperGUI._time_to_seconds(end) - VideoClipperGUI._time_to_seconds(start)
    req = ClipRequest(
        input_path="input.mp4",
        start=start,
        end=end,
        duration=duration,
        output="output.mp4",
        format="MP4",
        normalize=False,
        lufs="-14",
        mute=False,
        hw_accel=False,
    )
    assert req.duration == 14.5
    assert req.format == "MP4"


def test_playback_rates_cycling():
    class DummyVLC:
        available = False

        def set_rate(self, rate):
            pass

    gui = object.__new__(VideoClipperGUI)
    gui.player_state = PlayerState(rate=1.0)
    gui.vlc_player = DummyVLC()

    gui._cycle_playback_rate(1)
    assert gui.player_state.rate == 1.25
    gui._cycle_playback_rate(10)
    assert gui.player_state.rate == VideoClipperGUI.PLAYBACK_RATES[-1]
    gui._cycle_playback_rate(-10)
    assert gui.player_state.rate == VideoClipperGUI.PLAYBACK_RATES[0]


def test_volume_shortcut_adjustment_is_clamped():
    class DummyVolumeVar:
        def set(self, value):
            self.value = value

    class DummyVLC:
        available = False

    gui = object.__new__(VideoClipperGUI)
    gui.player_state = PlayerState(volume=98)
    gui.volume_var = DummyVolumeVar()
    gui.vlc_player = DummyVLC()

    gui._adjust_volume(5)
    assert gui.player_state.volume == 100
    assert gui.volume_var.value == 100

    gui._adjust_volume(-105)
    assert gui.player_state.volume == 0
    assert gui.volume_var.value == 0


def test_processing_state_updates_fullscreen_clip_button():
    class DummyButton:
        def config(self, **kwargs):
            self.options = kwargs

    gui = object.__new__(VideoClipperGUI)
    gui.run_btn = DummyButton()
    gui.fullscreen_run_btn = DummyButton()
    gui.cancel_btn = DummyButton()

    gui._set_ui_state(processing=True)
    assert gui.fullscreen_run_btn.options["state"] == "disabled"

    gui._set_ui_state(processing=False)
    assert gui.fullscreen_run_btn.options["state"] == "normal"


def test_browse_file_stops_preview_before_opening_dialog(monkeypatch):
    events = []

    class DummyRoot:
        def focus_set(self):
            pass

    gui = object.__new__(VideoClipperGUI)
    gui.stop_preview = lambda: events.append("stop")
    gui.root = DummyRoot()
    monkeypatch.setattr(
        "video_clipper_gui.filedialog.askopenfilename",
        lambda **_kwargs: events.append("dialog") or "",
    )

    gui.browse_file()

    assert events == ["stop", "dialog"]
