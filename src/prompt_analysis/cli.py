import click


@click.group()
def main():
    """A command-line tool"""
    pass


@main.command()
def hello():
    """Say hello."""
    click.echo("Hello from prompt-analysis!")


if __name__ == "__main__":
    main()
