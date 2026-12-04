"""Manage the Odoo server started from this Ubuntu checkout."""

import argparse
import fcntl
import os
from pathlib import Path
import select
import signal


PROJECT = Path(__file__).resolve().parents[1]
ODOO_BIN = PROJECT / "odoo-bin.py"
PYTHON = PROJECT / "venv/bin/python"
CONFIG = PROJECT / "odoo-wsl.conf"
LOCK = PROJECT / ".odoo-wsl.lock"
PROC = Path("/proc")


def is_project_server(process):
    try:
        if process.stat().st_uid != os.getuid():
            return False
        if not (process / "cwd").samefile(PROJECT):
            return False
        if not (process / "exe").samefile(PYTHON):
            return False
        args = (process / "cmdline").read_bytes().rstrip(b"\0").split(b"\0")
    except OSError:
        return False
    return (
        len(args) == 4
        and args[1] in (b"odoo-bin.py", b"./odoo-bin.py", os.fsencode(ODOO_BIN))
        and args[2] == b"-c"
        and args[3] in (b"odoo-wsl.conf", b"./odoo-wsl.conf", os.fsencode(CONFIG))
    )


def startup_in_progress():
    try:
        with LOCK.open("rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except FileNotFoundError:
        return False
    except BlockingIOError:
        return True
    return False


def stop_server(process):
    try:
        pidfd = os.pidfd_open(int(process.name))
    except ProcessLookupError:
        return True
    try:
        if not is_project_server(process):
            return True
        signal.pidfd_send_signal(pidfd, signal.SIGTERM)
        waiter = select.poll()
        waiter.register(pidfd, select.POLLIN)
        return bool(waiter.poll(30_000))
    except ProcessLookupError:
        return True
    finally:
        os.close(pidfd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("status", "stop"))
    parser.add_argument("--quiet", action="store_true")
    options = parser.parse_args()
    processes = [process for process in PROC.iterdir() if process.name.isdigit() and is_project_server(process)]

    if options.command == "status":
        if not options.quiet:
            if processes:
                pids = ", ".join(process.name for process in processes)
                print(f"Odoo đang chạy (PID {pids}).")
            elif startup_in_progress():
                print("Odoo đang khởi tạo hoặc dừng.")
            else:
                print("Odoo đang dừng.")
        return 0 if processes else 1

    if not processes:
        if startup_in_progress():
            print("Odoo đang khởi tạo hoặc dừng. Nếu đang cài lần đầu, nhấn Ctrl+C trong cửa sổ chạy start.sh.")
            return 1
        print("Odoo đã dừng.")
        return 0

    for process in processes:
        if not stop_server(process):
            print(f"Odoo (PID {process.name}) chưa dừng sau 30 giây.")
            return 1
    print("Đã dừng Odoo.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
