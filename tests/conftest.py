import pytest

from triage import memory


@pytest.fixture(autouse=True)
def isolated_memory(tmp_path, monkeypatch):
    monkeypatch.setattr(memory, "SAVED", tmp_path / "memory.metta")
