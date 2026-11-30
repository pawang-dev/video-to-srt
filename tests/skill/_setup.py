"""Import this first: isolates model/cache paths and makes the skill scripts importable."""
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills" / "video-to-srt" / "scripts"
os.environ["V2S_HOME"] = tempfile.mkdtemp(prefix="v2s_test_")
sys.path.insert(0, str(SCRIPTS))
