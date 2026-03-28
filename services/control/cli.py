import typer

from services.decision.policy import normalize_mode

app = typer.Typer()


@app.callback()
def main() -> None:
    pass


def format_status(queue_depth: int, latency_ms: int) -> str:
    return f"status queue={queue_depth} latency_ms={latency_ms}"


@app.command()
def status(
    queue_depth: int = typer.Option(0),
    latency_ms: int = typer.Option(0),
) -> None:
    typer.echo(format_status(queue_depth, latency_ms))


@app.command()
def mode(value: str = typer.Argument(...)) -> None:
    typer.echo(f"mode={normalize_mode(value)}")


if __name__ == "__main__":
    app()
