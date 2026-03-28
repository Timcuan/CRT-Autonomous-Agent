import typer

app = typer.Typer()


def format_status(queue_depth: int, latency_ms: int) -> str:
    return f"status queue={queue_depth} latency_ms={latency_ms}"


@app.command()
def status(queue_depth: int = 0, latency_ms: int = 0) -> None:
    typer.echo(format_status(queue_depth, latency_ms))


if __name__ == "__main__":
    app()
