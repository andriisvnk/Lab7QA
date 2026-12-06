import json


def intervals(output):
    rows = []
    for interval in json.loads(output)["intervals"]:
        total = interval["sum"]
        rows.append((total["start"], total["end"],
                     total["bytes"] / 1_000_000,
                     total["bits_per_second"] / 1_000_000))
    return rows
