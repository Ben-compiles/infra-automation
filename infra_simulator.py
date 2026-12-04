import json
import logging
from pathlib import Path

from pydantic import ValidationError

from src.machine import Machine
from src.validator import validate_instance

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "configs" / "instances.json"
LOG = ROOT / "logs" / "provisioning.log"


def setup_logging():
    LOG.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(LOG, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def get_machines():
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
                print(f"Invalid {error['loc'][0]}: {error['msg']}")
            continue

        if any(machine.name == name for machine in machines):
            print(f"That VM name is already in this session: {name}")
            continue

        machines.append(Machine(data["name"], data["os"], data["cpu"], data["ram"]))


def main():
    setup_logging()
    logging.info("Provisioning started")

    machines = get_machines()
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(
        json.dumps([machine.to_dict() for machine in machines], indent=2) + "\n",
        encoding="utf-8",
    )

    for machine in machines:
        machine.log_creation()

    logging.info("Saved %s VM configuration(s) to %s", len(machines), CONFIG)
    print(f"Saved {len(machines)} VM configuration(s) to {CONFIG}")


if __name__ == "__main__":
    main()
