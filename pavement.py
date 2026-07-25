"""Task runner for TallyCart. Run with `uv run paver <task>` (see `uv run paver help`)."""
from pathlib import Path

from paver.easy import task, cmdopts, sh, consume_args

ROOT = Path(__file__).resolve().parent
SERVER_DIR = ROOT / "server"


def _manage(args: str = "") -> None:
    sh(f"python manage.py {args}".strip(), cwd=SERVER_DIR)


@task
def runserver():
    """Start the Django development server."""
    _manage("runserver")


@task
def makemigrations():
    """Create new migrations based on model changes."""
    _manage("makemigrations")


@task
def migrate():
    """Apply database migrations."""
    _manage("migrate")


@task
def createsuperuser():
    """Create a Django admin user."""
    _manage("createsuperuser")


@task
def shell():
    """Open the Django shell."""
    _manage("shell")


@task
def showmigrations():
    """List all migrations and their status."""
    _manage("showmigrations")


@task
@cmdopts([
    ("app=", "a", "App label (e.g. products)"),
    ("migration=", "m", "Migration name/number (e.g. 0001)"),
])
def sqlmigrate(options):
    """Show SQL for a migration. Usage: paver sqlmigrate -a products -m 0001"""
    app = getattr(options, "app", None)
    migration = getattr(options, "migration", None)
    if not app or not migration:
        raise SystemExit("Usage: paver sqlmigrate -a <app> -m <migration>")
    _manage(f"sqlmigrate {app} {migration}")


@task
def check():
    """Run Django system checks."""
    _manage("check")


@task
def test():
    """Run the Django test suite and the logic/ pytest suite."""
    _manage("test")
    sh("pytest logic/", cwd=ROOT)


@task
def collectstatic():
    """Gather static files."""
    _manage("collectstatic")


@task
@consume_args
def startapp(args):
    """Create a new Django app. Usage: paver startapp <name>"""
    if not args:
        raise SystemExit("Usage: paver startapp <app_name>")
    _manage(f"startapp {args[0]}")


@task
@consume_args
def load_products_data(args):
    """Load products data from a CSV file, or download the default sheet if no path is given."""
    csv_path = args[0] if args else ""
    _manage(f"load_products_data {csv_path}".strip())


@task
def delete_migrations():
    """Delete all migration files (except __init__.py)."""
    for migration_file in SERVER_DIR.glob("*/migrations/*.py"):
        if migration_file.name != "__init__.py":
            migration_file.unlink()
            print(f"Deleted {migration_file.relative_to(ROOT)}")


@task
def celery_worker():
    """Run the Celery worker."""
    sh("celery -A server worker -l info", cwd=SERVER_DIR)


@task
def setup():
    """Sync dependencies and apply migrations for a fresh checkout."""
    sh("uv sync")
    _manage("migrate")
