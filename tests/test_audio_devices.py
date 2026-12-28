from soundboard.audio_devices import (
    AudioDeviceInfo,
    has_virtual_cable,
    list_audio_devices,
)


def _dev(name: str, ins: int, outs: int, hostapi: int) -> dict:
    return {
        "name": name,
        "max_input_channels": ins,
        "max_output_channels": outs,
        "hostapi": hostapi,
    }


def test_list_audio_devices_separates_input_and_output(monkeypatch):
    fake_devices = [
        _dev("Microphone (Realtek)", 2, 0, 0),
        _dev("Headphones (Realtek)", 0, 2, 0),
        _dev("CABLE Input (VB-Audio Virtual Cable)", 0, 2, 1),
        _dev("Microphone (Realtek)", 2, 0, 1),
    ]
    fake_hostapis = [{"name": "MME"}, {"name": "Windows WASAPI"}]

    monkeypatch.setattr("soundboard.audio_devices.sd.query_devices", lambda: fake_devices)
    monkeypatch.setattr("soundboard.audio_devices.sd.query_hostapis", lambda: fake_hostapis)

    inputs, outputs = list_audio_devices()

    assert len(inputs) == 1
    assert inputs[0].name == "Microphone (Realtek)"
    assert inputs[0].index == 3  # WASAPI preferred over MME
    assert [d.name for d in outputs] == [
        "Headphones (Realtek)",
        "CABLE Input (VB-Audio Virtual Cable)",
    ]


def test_list_audio_devices_handles_query_failure(monkeypatch):
    def _boom():
        raise OSError("Audio subsystem unavailable")

    monkeypatch.setattr("soundboard.audio_devices.sd.query_devices", _boom)

    inputs, outputs = list_audio_devices()
    assert inputs == []
    assert outputs == []


def test_has_virtual_cable_detection():
    no_cable = [
        AudioDeviceInfo(
            index=0,
            name="Speakers (Realtek)",
            host_api="Windows WASAPI",
            is_input=False,
        )
    ]
    with_cable = no_cable + [
        AudioDeviceInfo(
            index=1,
            name="CABLE Input (VB-Audio Virtual Cable)",
            host_api="Windows WASAPI",
            is_input=False,
        )
    ]

    assert has_virtual_cable(no_cable) is False
    assert has_virtual_cable(with_cable) is True
