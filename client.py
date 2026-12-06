import argparse
import subprocess
from parser import intervals


def client(host, rate="32M", udp=False, port=5201):
    args = ["iperf3", "-c", host, "-p", str(port), "-J",
            "-t", "4", "-i", "1", "-b", rate]
    if udp:
        args.append("-u")
    return subprocess.run(args, capture_output=True, text=True, timeout=12)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("host")
    p.add_argument("--udp", action="store_true")
    p.add_argument("--rate", default="32M")
    args = p.parse_args()
    run = client(args.host, args.rate, args.udp)
    if run.returncode or run.stderr.strip():
        raise SystemExit(run.stderr or run.stdout)
    rows = intervals(run.stdout)
    accepted = 0
    for start, end, size, speed in rows:
        if size > 2 and speed > 20:
            accepted += 1
            print(f"{start:.2f}-{end:.2f} s   {size:.3f} MB   {speed:.2f} Mbit/s")
    passed = accepted == len(rows) == 4
    print("PASS" if passed else "FAIL", f"({accepted}/{len(rows)})")
    raise SystemExit(0 if passed else 1)
