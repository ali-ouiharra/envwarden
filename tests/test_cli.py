import tempfile
from pathlib import Path
from envwarden.cli import scan_project

def test_detects_env_vars_and_secrets():
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)
        sample_code = root / "app.py"
        sample_code.write_text(
            'import os\n'
            'db = os.getenv("DATABASE_URL")\n'
            'port = os.environ["APP_PORT"]\n'
            'secret = "sk-ant-api03-1234567890abcdef1234567890"\n',
            encoding="utf-8"
        )

        found_vars, warnings = scan_project(root)
        assert "DATABASE_URL" in found_vars
        assert "APP_PORT" in found_vars
        assert len(warnings) == 1
        assert "Anthropic" in warnings[0]
