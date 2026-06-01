"""CLI for envguard."""
import click
from rich.console import Console
from rich.table import Table
from rich import box
from .validator import validate, load_env_file, parse_env

console = Console()

@click.group()
@click.version_option(version='1.0.0', prog_name='envguard')
def main():
    """🔒 Validate .env files — detect missing, extra, and insecure values."""
    pass

@main.command()
@click.option('--env', '-e', default='.env', help='Path to .env file')
@click.option('--example', '-x', default='.env.example', help='Path to .env.example')
@click.option('--strict', '-s', is_flag=True, help='Exit 1 on any violations')
def check(env, example, strict):
    """Validate .env against .env.example."""
    console.print(f"\n[bold cyan]envguard[/] checking {env} vs {example}\n")
    result = validate(env, example)

    if result.missing:
        console.print("[bold red]Missing keys:[/]")
        for k in result.missing: console.print(f"  ✗ {k}")
    if result.extra:
        console.print("[bold yellow]Extra keys (not in .env.example):[/]")
        for k in result.extra: console.print(f"  + {k}")
    if result.empty:
        console.print("[bold yellow]Empty values:[/]")
        for k in result.empty: console.print(f"  ∅ {k}")
    if result.secrets:
        console.print("[bold red]⚠ Potential secrets detected:[/]")
        for k, desc in result.secrets: console.print(f"  🔑 {k}: {desc}")
    if result.warnings:
        for w in result.warnings: console.print(f"[yellow]! {w}[/]")

    console.print(f"\nScore: [bold]{result.score}/100[/]")
    if result.ok:
        console.print("[bold green]✓ All checks passed![/]")
    else:
        console.print("[bold red]✗ Issues found.[/]")
        if strict: raise SystemExit(1)

@main.command()
def init():
    """Create .env.example from current .env."""
    env = load_env_file('.env')
    if not env:
        console.print("[red]No .env file found[/]"); return
    lines = [f'{k}=' for k in env]
    Path('.env.example').write_text('\n'.join(lines) + '\n')
    console.print(f"[green]Created .env.example with {len(lines)} keys[/]")

@main.command()
@click.option('--env', '-e', default='.env')
@click.option('--example', '-x', default='.env.example')
def diff(env, example):
    """Show diff between .env and .env.example."""
    result = validate(env, example)
    table = Table(title="envguard diff", box=box.ROUNDED)
    table.add_column("Key", style="cyan")
    table.add_column("Status")
    for k in result.missing: table.add_row(k, "[red]MISSING[/]")
    for k in result.extra: table.add_row(k, "[yellow]EXTRA[/]")
    console.print(table)

if __name__ == '__main__':
    main()
