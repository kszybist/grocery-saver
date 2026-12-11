"""Add Grocery Saver to Claude Desktop on this computer.

Quit Claude Desktop first, then run from the repository folder:
    macOS/Linux: ./.venv/bin/python setup_claude_desktop.py
    Windows:     .venv\\Scripts\\python.exe setup_claude_desktop.py

It asks only for the database password. Add --proxy if you connect through
the Cloud SQL Auth Proxy, or --advanced to change the host, port, database
or user.
"""

import json
import os
import platform
import shutil
import sys
from datetime import datetime
from getpass import getpass
from pathlib import Path

REPO = Path(__file__).resolve().parent
SERVER_NAME = "grocery-saver"
DEFAULT_HOST = "136.108.153.154"


def config_path() -> Path:
    """Return the Claude Desktop config file location for this operating system."""
    system = platform.system()
    if system == "Darwin":
        return (
            Path.home()
            / "Library/Application Support/Claude/claude_desktop_config.json"
        )
    if system == "Windows":
        return Path(os.environ["APPDATA"]) / "Claude" / "claude_desktop_config.json"
    return Path.home() / ".config/Claude/claude_desktop_config.json"


def venv_python() -> Path:
    """Return the repository's virtual-environment Python, or exit if missing."""
    if platform.system() == "Windows":
        python = REPO / ".venv" / "Scripts" / "python.exe"
    else:
        python = REPO / ".venv" / "bin" / "python"
    if not python.exists():
        sys.exit(
            f"No virtual environment found at {python}.\n"
            "Create it first: python3.13 -m venv .venv, then install requirements.txt."
        )
    return python


def ask(prompt: str, default: str) -> str:
    """Ask a question in the terminal and return the answer or the default."""
    answer = input(f"{prompt} [{default}]: ").strip()
    return answer or default


def collect_settings(using_proxy: bool, advanced: bool) -> dict:
    """Build the database settings, asking only for what is needed.

    Input: whether the Cloud SQL Auth Proxy is used, and whether to ask for
    every setting instead of using the team defaults.
    Output: the settings as Claude Desktop environment variables.
    """
    host = "127.0.0.1" if using_proxy else DEFAULT_HOST
    settings = {
        "GROCERY_MCP_TRANSPORT": "stdio",
        "PGHOST": host,
        "PGPORT": "5432",
        "PGDATABASE": "grocery_saver",
        "PGUSER": "grocery-saver",
        "PGSSLMODE": "disable" if using_proxy else "require",
    }
    if advanced:
        print("Press Enter to accept the value in brackets.")
        for key, label in [
            ("PGHOST", "Database host"),
            ("PGPORT", "Port"),
            ("PGDATABASE", "Database name"),
            ("PGUSER", "Database user"),
        ]:
            settings[key] = ask(label, settings[key])
    else:
        print(f"Connecting to {host} as grocery-saver.")
    settings["PGPASSWORD"] = getpass("Database password (hidden): ")
    if not settings["PGPASSWORD"]:
        sys.exit("A password is required.")
    return settings


def test_connection(settings: dict) -> bool:
    """Try one query with the given settings and report the result.

    Input: the environment settings from collect_settings.
    Output: True if the database answered, False otherwise.
    """
    try:
        import psycopg
    except ImportError:
        print("psycopg is not installed; skipping the connection test.")
        return True
    try:
        with psycopg.connect(
            host=settings["PGHOST"],
            port=settings["PGPORT"],
            dbname=settings["PGDATABASE"],
            user=settings["PGUSER"],
            password=settings["PGPASSWORD"],
            sslmode=settings["PGSSLMODE"],
            connect_timeout=5,
        ) as connection:
            count = connection.execute(
                "SELECT COUNT(*) FROM store_products"
            ).fetchone()[0]
        print(f"Connected: store_products has {count} rows.")
        return True
    except Exception as error:
        message = str(error).strip().splitlines()[0]
        print(f"Connection failed: {message}")
        if "refused" in message.lower():
            print("Hint: if you use the proxy, start cloud-sql-proxy first.")
        elif "timeout" in message.lower():
            print(
                "Hint: your IP may not be on the database's Authorized networks, "
                "or the proxy is not running."
            )
        elif "password" in message.lower():
            print("Hint: check the user name and password.")
        return False


def update_config(path: Path, entry: dict) -> None:
    """Add or replace the grocery-saver entry, keeping all other settings.

    Input: the config file path and the server entry to write.
    Output: none; the file is written and the old one is backed up.
    """
    config = {}
    if path.exists() and path.read_text(encoding="utf-8").strip():
        try:
            config = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            sys.exit(f"{path} is not valid JSON ({error}). Fix it, then rerun.")
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        backup = path.with_name(f"{path.name}.{stamp}.bak")
        shutil.copy2(path, backup)
        print(f"Backed up the existing config to {backup}")

    config.setdefault("mcpServers", {})[SERVER_NAME] = entry
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    """Collect settings, test them and write the Claude Desktop config."""
    print("Quit Claude Desktop completely before continuing.\n")
    python = venv_python()
    settings = collect_settings("--proxy" in sys.argv, "--advanced" in sys.argv)

    if not test_connection(settings):
        if ask("Save the config anyway? (y/n)", "n").lower() != "y":
            sys.exit("Nothing was changed.")

    entry = {
        "command": str(python),
        "args": [str(REPO / "grocery_mcp.py")],
        "env": settings,
    }
    path = config_path()
    update_config(path, entry)
    print(f"\nAdded '{SERVER_NAME}' to {path}")
    print("Now open Claude Desktop and ask:")
    print('  "How much is creamy peanut butter, 16 oz, at each store?"')


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("\nStopped. Nothing was changed.")
