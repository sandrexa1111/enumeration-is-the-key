# Enumeration Is the Key

Small Python networking exercise from my earlier cybersecurity learning work.

The repository contains a TCP port scanner that resolves a host, scans an explicit port range, and reports open TCP ports. It uses only the Python standard library.

## Usage

```bash
python port_scanner.py 127.0.0.1 --start 1 --end 1024
```

Options:

```text
--start     first port in the range
--end       last port in the range
--timeout   connection timeout in seconds
--workers   maximum concurrent scan workers
```

## Scope

This is a learning project, not a production security scanner. Only scan systems you own or have explicit permission to test.
