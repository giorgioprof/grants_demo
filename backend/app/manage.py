import importlib
from pathlib import Path

import asyncclick as click
from alembic import command
from alembic.config import Config
from sqlmodel import select

from app.core.settings import settings
from app.database.database import engine


@click.group()
async def cli() -> None:
    """Main entry point for the CLI."""
    pass


@cli.command()
@click.argument("setting")
async def get_setting(setting: str) -> None:
    """Get the setting value"""
    if not hasattr(settings, setting):
        click.echo(f"Invalid setting {setting}")
    else:
        click.echo(f"setting.{setting} = {getattr(settings, setting, 'Not Set')}")


@cli.command()
async def get_all_settings() -> None:
    """Get all the settings values"""
    for key, val in settings:
        click.echo(f"{click.style(key, fg='green')}:\t{click.style(val, fg='magenta')}")


@cli.command()
@click.argument("message")
async def make_migrations(message: str) -> None:
    """Create new migration with a MESSAGE"""
    try:
        click.secho("Auto generating migrations", fg="green")
        alembic_cfg = Config(Path("/app/app/alembic.ini"))
        command.revision(autogenerate=True, message=message, config=alembic_cfg)
        click.secho("Finished generating migrations", fg="green")
    except Exception as ex:
        click.secho(f"Error: {ex}", fg="red")


@cli.command()
async def migrate() -> None:  # pragma: no cover
    """Apply migrations to database"""
    try:
        click.secho("Running migrations", fg="green")
        alembic_cfg = Config(Path("/app/app/alembic.ini"))
        command.upgrade(alembic_cfg, "head")
        click.secho("Finished migrations", fg="green")
    except Exception as ex:
        click.secho(f"Error: {ex}", fg="red")
    finally:
        await engine.dispose()


@cli.command()
async def apply_fixtures(raise_on_error: bool = False) -> None:  # pragma: no cover
    """Apply existing data fixtures"""
    try:
        fixtures_dir = settings.BASE_DIR / "database" / "fixtures"
        for fixture in fixtures_dir.iterdir():
            if (
                fixture.is_file()
                and fixture.name.endswith(".py")
                and not fixture.name.startswith("__")
            ):
                fixture_name = fixture.name[:-3]
                module = importlib.import_module(
                    f"app.database.fixtures.{fixture_name}"
                )
                if hasattr(module, "apply_fixtures"):
                    click.secho(f"Applying fixtures for {fixture_name}", fg="green")
                    await module.apply_fixtures()
        click.secho("All fixtures applied", fg="green")
    except Exception as ex:
        if raise_on_error:
            raise ex
        click.secho(f"Error: {ex}", fg="red")
    finally:
        await engine.dispose()


@cli.command()
@click.pass_context
async def initialize(ctx: click.Context) -> None:
    await ctx.invoke(migrate)
    try:
        await ctx.invoke(apply_fixtures, raise_on_error=True)
    except Exception as ex:
        await engine.dispose()
        raise click.ClickException(str(ex)) from ex
    await engine.dispose()




if __name__ == "__main__":
    cli(_anyio_backend="asyncio")
