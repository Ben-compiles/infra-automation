import logging


class Machine:
    def __init__(self, name, os_name, cpu, ram):
        self.name = name
        self.os_name = os_name
        self.cpu = cpu
        self.ram = ram

    def to_dict(self):
        return {
            "name": self.name,
            "os": self.os_name,
            "cpu": self.cpu,
            "ram": self.ram,
        }

    def log_creation(self):
        logging.info(
            "Mock provisioning machine %s: %s, %s, %s",
            self.name,
            self.os_name,
            self.cpu,
            self.ram,
        )
