import json
import logging
from pathlib import Path
import subprocess
import sys
from tempfile import NamedTemporaryFile

from pydantic import ValidationError

from src.logger import setup_logging
from src.machine import Machine
from src.validator import validate_instance

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "configs" / "instances.json"
SCRIPT = ROOT / "scripts" / "setup_nginx.sh"


def get_user_input():
    machines = []
    while True:
        name = input("VM name (or done): ").strip()
        if name.lower() == "done":
            return machines
        data = {
            "name": name,
            "os": input("OS (Ubuntu/CentOS/Arch): ").strip(),
            "cpu": input("CPU (e.g. 2vCPU): ").strip(),
            "ram": input("RAM (e.g. 4GB): ").strip(),
        }
        try:
            validate_instance(data)
        except ValidationError as exc:
            for error in exc.errors():
                logging.warning("Invalid %s: %s", error["loc"][0], error["msg"])
            continue
        if any(machine.name == name for machine in machines):
            logging.warning("Duplicate VM name: %s", name)
            continue
        machines.append(
    Machine(data["name"], data["os"], data["cpu"], data["ram"])
)


def save_config(machines):
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=CONFIG.parent, delete=False
    ) as output:
        temporary_path = Path(output.name)
        try:
            json.dump([machine.to_dict() for machine in machines], output, indent=4)
            output.write("\n")
            output.close()
            temporary_path.replace(CONFIG)
        finally:
            temporary_path.unlink(missing_ok=True)


def choose_setup_mode():
    while True:
        answer = input("Install and start Nginx in this Arch VM? [y/N]: ").strip().lower()
        if answer == "y":
            return "--install"
        if answer in ("", "n"):
            return "--dry-run"
        print("Enter y or n.")


def main():
    try:
        setup_logging()
    except OSError as exc:
        print(f"Cannot open the provisioning log: {exc}", file=sys.stderr)
        return 1

    logging.info("Provisioning started")
    try:
        machines = get_user_input()
        if not machines:
            logging.info("No machines entered")
            return 0
        mode = choose_setup_mode()
        save_config(machines)
        logging.info("Saved %s VM configurations to configs/instances.json", len(machines))
        for machine in machines:
            machine.log_creation()
        subprocess.run(["bash", str(SCRIPT), mode], check=True)
        logging.info("Provisioning completed successfully")
        return 0
    except subprocess.CalledProcessError as exc:
        logging.error("Nginx setup script failed with exit %s", exc.returncode)
        return 1
    except (EOFError, KeyboardInterrupt):
        logging.error("Provisioning cancelled before completion")
        return 1
    except OSError as exc:
        logging.error("Provisioning failed: %s", exc)
        return 1
    finally:
        logging.info("Provisioning finished")


if __name__ == "__main__":
    raise SystemExit(main())