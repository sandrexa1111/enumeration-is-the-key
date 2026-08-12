"""Small TCP port-scanning exercise for hosts you own or are authorized to test."""

from __future__ import annotations

import argparse
import socket
from concurrent.futures import ThreadPoolExecutor, as_completed


def scan_port(host: str, port: int, timeout: float) -> bool:
    """Return True when a TCP connection to ``host:port`` succeeds."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(timeout)
            return sock.connect_ex((host, port)) == 0
    except OSError:
        return False


def scan_range(
    host: str,
    start_port: int,
    end_port: int,
    timeout: float = 0.5,
    workers: int = 64,
) -> list[int]:
    """Scan an inclusive TCP port range and return the open ports."""
    address = socket.gethostbyname(host)
    ports = range(start_port, end_port + 1)
    open_ports: list[int] = []

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {
            executor.submit(scan_port, address, port, timeout): port for port in ports
        }
        for future in as_completed(futures):
            port = futures[future]
            if future.result():
                open_ports.append(port)

    return sorted(open_ports)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scan a TCP port range on a host you are authorized to test."
    )
    parser.add_argument("host", nargs="?", default="127.0.0.1")
    parser.add_argument("--start", type=int, default=1, dest="start_port")
    parser.add_argument("--end", type=int, default=1024, dest="end_port")
    parser.add_argument("--timeout", type=float, default=0.5)
    parser.add_argument("--workers", type=int, default=64)
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if not 1 <= args.start_port <= args.end_port <= 65535:
        raise SystemExit("Port range must satisfy 1 <= start <= end <= 65535")
    if args.timeout <= 0:
        raise SystemExit("Timeout must be greater than zero")
    if args.workers <= 0:
        raise SystemExit("Workers must be greater than zero")

    try:
        open_ports = scan_range(
            args.host,
            args.start_port,
            args.end_port,
            timeout=args.timeout,
            workers=args.workers,
        )
    except socket.gaierror as exc:
        raise SystemExit(f"Could not resolve host: {args.host}") from exc

    if open_ports:
        print("Open TCP ports:", ", ".join(map(str, open_ports)))
    else:
        print("No open TCP ports found in the selected range.")


if __name__ == "__main__":
    main()
