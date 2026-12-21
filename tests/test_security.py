from __future__ import annotations

import pickle
from pathlib import Path

from cowriex.sensor.downloads import save_captured_payload
from cowriex.sensor.fingerprint import load_or_create_host_key
from cowriex.sensor.limits import ConnectionLimiter
from cowriex.vfs import VirtualFileSystem


def test_vfs_from_pickle_blocks_unsafe_globals_and_bad_files(tmp_path: Path) -> None:
    class Evil:
        def __reduce__(self):
            return (abs, (-5,))

    evil_path = tmp_path / "evil.pickle"
    evil_path.write_bytes(pickle.dumps(Evil()))
    assert VirtualFileSystem.from_pickle(str(evil_path))._entries == {}

    missing = tmp_path / "missing.pickle"
    assert VirtualFileSystem.from_pickle(str(missing))._entries == {}

    corrupt = tmp_path / "corrupt.pickle"
    corrupt.write_bytes(b"not a pickle")
    assert VirtualFileSystem.from_pickle(str(corrupt))._entries == {}


async def test_host_key_sets_private_permissions(tmp_path: Path, monkeypatch) -> None:
    modes: list[int] = []
    monkeypatch.setattr(Path, "chmod", lambda self, mode: modes.append(mode))
    key_path = tmp_path / "host_key"
    await load_or_create_host_key(key_path)
    assert modes == [0o600]
    await load_or_create_host_key(key_path)
    assert modes == [0o600, 0o600]


def test_limiter_rejection_does_not_grow_state_and_capacity_is_bounded() -> None:
    limiter = ConnectionLimiter(max_per_ip=1, max_total=1, max_entries=2)
    assert limiter.acquire_nowait("1.1.1.1") is True
    assert limiter.acquire_nowait("2.2.2.2") is False
    assert set(limiter._ips) == {"1.1.1.1"}
    limiter.release_nowait("1.1.1.1")
    for index in range(5):
        ip = f"9.9.9.{index}"
        assert limiter.acquire_nowait(ip) is True
        limiter.release_nowait(ip)
    assert len(limiter._ips) <= 2


def test_captured_payload_cannot_escape_quarantine_directory(tmp_path: Path) -> None:
    download_dir = tmp_path / "downloads"
    meta = save_captured_payload(b"payload", download_dir, filename="../../evil.sh")
    outfile = Path(meta["outfile"])
    assert outfile.parent == download_dir
    assert outfile.name == meta["sha256"]
    assert meta["filename"] == "../../evil.sh"
    assert not (tmp_path / "evil.sh").exists()
