from system_control import stats
from vision_module import screenshot
from memory_module import init_db, add_note

def test_stats():
    assert "CPU:" in stats()

def test_memory():
    init_db()
    add_note("test eslatma")

def test_screenshot():
    path = screenshot("test")
    assert path.exists() and path.stat().st_size > 0
