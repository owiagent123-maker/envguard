"""CLI for envguard."""
import click
from rich.console import Console
from rich.table import Table
from pathlib import Path
from .validator import validate

console = Console()

@click.group()
@click.version_option(version="1.0.0", prog_name="envguard")
def main():
    """🛡️ envguard — Validate .env files against .env.example."""
    pass

@main.command()
@click.option('--example', '-e', default='.env.example', help='Path to .env.example')
@click.option('--env', 'env_file', default='.env', help='Path to .env')
@click.option('--strict', is_flag=True, help='Fail on extra variables too')
def check(example, env_file, strict):
    """Validate .env against .env.example."""
    example_path = Path(example)
    env_path = Path(env_file)

    if not example_path.exists():
        console.print(f"[red]Error:[/] {example} not found"); raise SystemExit(1)
    if not env_path.exists():
        console.print(f"[red]Error:[/] {env_file} not found"); raise SystemExit(1)

    result = validate(example_path, env_path)
    has_errors = bool(result.missing or result.secrets or result.empty)

    if result.missing:
        table = Table(title="Missing Variables", style="red")
        table.add_column("Variable")
        for name in result.missing: table.add_row(name)
        console.print(table)

    if result.extra:
        style = "yellow" if strict else "dim"
        table = Table(title="Extra Variables", style=style)
        table.add_column("Variable")
        for name in result.extra: table.add_row(name)
        console.print(table)
        if strict: has_errors = True

    if result.secrets:
        table = Table(title="Potential Secrets", style="red")
        table.add_column("Variable"); table.add_column("Issue")
        for name, desc in result.secrets: table.add_row(name, desc)
        console.print(table)

    if result.empty:
        table = Table(title="Empty Values", style="yellow")
        table.add_column("Variable")
        for name in result.empty: table.add_row(name)
        console.print(table)

    if has_errors:
        console.print("[red]❌ Validation failed[/]")
        raise SystemExit(1)
    else:
        console.print("[green]✅ .env is valid[/]")

@main.command()
def init():
    """Create .env.example from current .env."""
    env_path = Path('.env')
    example_path = Path('.env.example')
    if not env_path.exists():
        console.print("[red]No .env file found[/]"); raise SystemExit(1)
    if example_path.exists():
        console.print("[yellow].env.example already exists[/]"); raise SystemExit(1)
    lines = []
    for line in env_path.read_text().splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith('#'):
            lines.append(stripped)
        else:
            name = stripped.split('=', 1)[0].replace('export ', '')
            lines.append(f"{name}=[]")
    example_path.write_text('\n'.join(lines) + '\n')
    console.print("[green]✅ Created .env.example[/]")

@main.command()
def diff():
    """Show differences between .env and .env.example."""
    check.callback('.env.example', '.env', False)

if __name__ == '__main__':
    main()
