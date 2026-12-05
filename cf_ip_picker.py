#!/usr/bin/env python3
"""cf-ip-picker: test Cloudflare IPs and rank them by latency.

Why: if you run a self-use node through Cloudflare (e.g. an edgetunnel /
VLESS deployment on Cloudflare Pages), the IP you connect to matters a lot.
This tool TCP-connects to a list of candidate Cloudflare IPs on port 443,
measures the handshake latency, and prints the fastest ones so you can put
them in v2rayN / Clash / sing-box as the server address.

Usage:
    python3 cf_ip_picker.py                  # test the built-in list
    python3 cf_ip_picker.py --top 5          # show only the fastest 5
    python3 cf_ip_picker.py --ips ips.txt    # test IPs from your own file
    python3 cf_ip_picker.py --out fast.txt   # also save the fastest IPs

Only the Python standard library is used. No API keys, no accounts.
"""

import argparse
import socket
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

DEFAULT_PORT = 443
DEFAULT_TIMEOUT = 3.0
DEFAULT_WORKERS = 32

# A starter set of Cloudflare anycast IPs (from Cloudflare's published
# ranges). These are anycast addresses, so the "best" one depends on where
# you are; that is exactly what this tool measures. Add your own to ips.txt.
BUILTIN_IPS = [
    "104.16.0.1", "104.16.1.1", "104.17.0.1", "104.17.1.1",
    "104.18.0.1", "104.18.1.1", "104.19.0.1", "104.19.1.1",
    "104.20.0.1", "104.20.1.1", "104.21.0.1", "104.21.1.1",
    "104.22.0.1", "104.22.1.1", "104.24.0.1", "104.24.1.1",
    "104.25.0.1", "104.25.1.1", "104.26.0.1", "104.26.1.1",
    "104.27.0.1", "104.27.1.1", "104.28.0.1", "104.28.1.1",
    "172.67.0.1", "172.67.1.1", "172.67.10.1", "172.67.20.1",
    "1.1.1.1", "1.0.0.1",
]


def load_ips(path):
    ips = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                ips.append(line.split()[0])
    return ips


def probe(ip, port, timeout):
    """Return latency in ms, or None if the connect failed / timed out."""
    start = time.monotonic()
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return (time.monotonic() - start) * 1000.0
    except OSError:
        return None


def main():
    parser = argparse.ArgumentParser(description="Rank Cloudflare IPs by latency.")
    parser.add_argument("--ips", help="file with one IP per line (default: built-in list)")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="TCP port to test (default 443)")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT, help="connect timeout in seconds (default 3)")
    parser.add_argument("--top", type=int, default=10, help="how many fastest IPs to show (default 10)")
    parser.add_argument("--out", help="also write the fastest IPs to this file, one per line")
    args = parser.parse_args()

    ips = load_ips(args.ips) if args.ips else list(BUILTIN_IPS)
    ips = sorted(set(ips))
    print(f"Testing {len(ips)} IPs on port {args.port} ...", file=sys.stderr)

    results = []
    with ThreadPoolExecutor(max_workers=DEFAULT_WORKERS) as pool:
        futures = {pool.submit(probe, ip, args.port, args.timeout): ip for ip in ips}
        for future in as_completed(futures):
            ip = futures[future]
            ms = future.result()
            if ms is not None:
                results.append((ms, ip))

    results.sort()
    if not results:
        print("No IP responded. Check your network / proxy and try again.", file=sys.stderr)
        return 1

    print(f"{'rank':>4}  {'ip':<15}  {'latency':>8}")
    for rank, (ms, ip) in enumerate(results[: args.top], 1):
        print(f"{rank:>4}  {ip:<15}  {ms:>7.1f} ms")

    failed = len(ips) - len(results)
    if failed:
        print(f"({failed} IPs did not respond)", file=sys.stderr)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            for ms, ip in results[: args.top]:
                f.write(ip + "\n")
        print(f"Saved fastest {min(args.top, len(results))} IPs to {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
