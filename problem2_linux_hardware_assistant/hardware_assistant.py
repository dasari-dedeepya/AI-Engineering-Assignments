"""Read-only Linux hardware/system information assistant."""
import platform
import shutil
import subprocess

ALLOWED_COMMANDS = {
    "cpu": ["lscpu"],
    "memory": ["free", "-h"],
    "storage": ["lsblk", "-o", "NAME,SIZE,TYPE,MOUNTPOINT"],
    "pci_devices": ["lspci"],
}

def run_read_only(command):
    executable = command[0]
    if not shutil.which(executable):
        return f"{executable}: command not installed"
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=10, check=False
        )
        output = result.stdout.strip() or result.stderr.strip()
        return output if output else f"{executable}: no output (exit code {result.returncode})"
    except subprocess.TimeoutExpired:
        return f"{executable}: timed out"
    except OSError as exc:
        return f"{executable}: unable to run ({exc})"

def main():
    print("=" * 60)
    print("LINUX HARDWARE ASSISTANT (read-only)")
    print("=" * 60)
    print(f"System: {platform.system()} {platform.release()}")
    print(f"Machine: {platform.machine()}")
    if platform.system() != "Linux":
        print("\nThis tool is designed for Linux. Run it on a Linux machine or WSL2.")
        return
    for section, command in ALLOWED_COMMANDS.items():
        print(f"\n--- {section.replace('_', ' ').upper()} ---")
        print(run_read_only(command))

if __name__ == "__main__":
    main()
