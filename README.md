DevOps Infrastructure Provisioning Simulator
A Python tool that validates VM details, saves them to JSON, and simulates provisioning. An optional Bash script can install Nginx on the Arch Linux host. The VMs themselves are not created; AWS and Terraform are future enhancements.

Setup
On Arch Linux, install prerequisites and create a virtual environment:

```
sudo pacman -Syu --needed python git bash sudo
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```


```
python infra_simulator.py
```

Enter VM details, then type done. The default is a dry run. Configurations are saved to configs/instances.json; logs are written to logs/provisioning.log.

To test real Nginx installation, run the script on a disposable Arch Linux VM and explicitly choose the install option. It installs Nginx on that host, not on the simulated VMs.
