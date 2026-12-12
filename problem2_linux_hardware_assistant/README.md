# Problem 2: Linux Hardware Assistant

A read-only Python CLI that gathers basic system and hardware details using a fixed allow-list of Linux commands.

## Requirements
- Linux operating system
- Python 3.10+
- Optional utilities: `lscpu`, `free`, `lsblk`, `lspci`

## Run
```bash
cd problem2_linux_hardware_assistant
python3 hardware_assistant.py
```

The script does not install software, change system settings, or run arbitrary user-supplied shell commands. If a utility is unavailable, it reports that the information could not be collected.

## Windows users
This is intended to run on Linux. On Windows, use a Linux environment such as WSL2 if available.
