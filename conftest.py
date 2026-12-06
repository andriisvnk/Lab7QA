import getpass
import os
import time
from pathlib import Path

import paramiko
import pytest
from client import client as measure


@pytest.fixture
def server():
    host = os.getenv("SERVER", "192.0.2.2")
    with paramiko.SSHClient() as ssh:
        ssh.load_host_keys(os.getenv("HOST_KEYS", ".keys/hosts"))
        ssh.connect(host, username=os.getenv("SSH_USER", getpass.getuser()),
                    key_filename=os.getenv("SSH_KEY", ".keys/client"),
                    allow_agent=False, look_for_keys=False, timeout=5)
        _, output, _ = ssh.exec_command(
            "exec timeout 18 iperf3 -s -1 --forceflush", timeout=5)
        try:
            while "Server listening" not in output.readline():
                if output.channel.exit_status_ready():
                    pytest.fail("iperf3 server did not start")
                time.sleep(0.05)
            print(f"SSH {host} | iperf3 listening on 5201")
            yield host
        finally:
            output.channel.close()


@pytest.fixture
def client(server):
    rate = os.getenv("RATE", "32M")
    port = int(os.getenv("PORT", "5201"))
    run = measure(server, rate=rate, port=port)
    path = Path(f"tcp-{rate}-{port}.json")
    path.write_text(run.stdout)
    return run
