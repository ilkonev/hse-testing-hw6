import os
import socket
import time
from http.client import HTTPConnection, HTTPException
import pytest
from subprocess import Popen, PIPE
from pathlib import Path
from random import randint

from ru.hse.client.Client import Client


def _server_is_ready(host: str, port: int) -> bool:
    connection = HTTPConnection(host, port, timeout=0.3)
    try:
        connection.request("GET", "/")
        response = connection.getresponse()
        return response.status == 200 and b"/register" in response.read()
    except (OSError, HTTPException):
        return False
    finally:
        connection.close()


def _wait_server_ready(
    host: str, port: int, process: Popen, timeout_s: float = 10.0
) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        if process.poll() is not None:
            raise RuntimeError(
                f"Server process exited with status {process.returncode}"
            )
        if _server_is_ready(host, port):
            return
        time.sleep(0.1)
    raise RuntimeError(
        f"Server API did not become ready on {host}:{port} within {timeout_s}s"
    )


def _ensure_port_available(host: str, port: int) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        try:
            probe.bind((host, port))
        except OSError as error:
            raise RuntimeError(f"Test server port {port} is already in use") from error


class TestServerClientSystem:
    @pytest.fixture(scope="module", autouse=True)
    def server_for_tests(self):
        server_url = os.getenv("SERVER_URL")
        if server_url:
            yield "external-server"
            return

        project_root = Path(__file__).resolve().parents[4]
        server_dir = project_root / "server"
        jar_path = server_dir / "HomeTask04Java.jar"

        _ensure_port_available("127.0.0.1", 7000)
        process = Popen(
            ["java", "-jar", jar_path.name],
            cwd=str(server_dir),
            stdin=PIPE,
            stdout=PIPE,
            stderr=PIPE,
            text=True,
        )

        _wait_server_ready("127.0.0.1", 7000, process, timeout_s=12)

        yield "local-server"

        try:
            if process.stdin:
                process.stdin.write("stop\n")
                process.stdin.flush()
        except Exception:
            pass

        try:
            process.wait(timeout=5)
        except Exception:
            try:
                process.terminate()
                process.wait(timeout=3)
            except Exception:
                try:
                    process.kill()
                except Exception:
                    pass

    def setup_method(self):
        server_url = os.getenv("SERVER_URL") or "http://127.0.0.1:7000"
        self.client = Client(server_url, None)

    def test_client_register_success(self):
        # arrange
        rand_value = randint(0, 2000)
        login = f"loginRegisterCorrect_{rand_value}"

        # act
        account = self.client.register(login, "somePassword")

        # assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)

    def test_client_login_success(self):
        # arrange
        rand_value = randint(0, 2000)
        login = f"loginCorrectForRelogin_{rand_value}"
        account = self.client.register(login, "somePassword")
        self.client.logout(account)

        # act
        account = self.client.login(login, "somePassword")

        # assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)
