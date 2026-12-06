import json
from parser import intervals


def test_throughput(client):
    assert not client.stderr.strip(), client.stderr
    error = json.loads(client.stdout).get("error")
    assert client.returncode == 0 and not error, error
    rows = intervals(client.stdout)
    assert len(rows) == 4, "Expected four measurement intervals"
    for start, end, size, speed in rows:
        print(f"{start:.2f}-{end:.2f} s   {size:.3f} MB   {speed:.2f} Mbit/s")
        assert size > 2, f"Transfer {size:.3f} MB <= 2 MB"
        assert speed > 20, f"Bitrate {speed:.2f} Mbit/s <= 20 Mbit/s"
