from typer.testing import CliRunner

from services.control.cli import app


runner = CliRunner()


def test_status_command_invocation_outputs_status_line():
    result = runner.invoke(app, ["status", "--queue-depth", "3", "--latency-ms", "1200"])
    assert result.exit_code == 0
    assert "queue=3" in result.output
    assert "latency_ms=1200" in result.output
