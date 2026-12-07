import socket
import struct


class RconClient:
    def __init__(self, host: str = "127.0.0.1", port: int = 25576, password: str = "ashenr5", timeout: float = 10.0):
        self.host = host
        self.port = port
        self.password = password
        self.timeout = timeout
        self.sock: socket.socket | None = None
        self.req_id = 0

    def __enter__(self):
        self.sock = socket.create_connection((self.host, self.port), timeout=self.timeout)
        self._send(3, self.password)
        return self

    def __exit__(self, exc_type, exc, tb):
        if self.sock:
            self.sock.close()
            self.sock = None

    def _send(self, pkt_type: int, payload: str) -> str:
        assert self.sock is not None
        self.req_id += 1
        rid = self.req_id
        data = struct.pack("<ii", rid, pkt_type) + payload.encode("utf-8") + b"\x00\x00"
        self.sock.sendall(struct.pack("<i", len(data)) + data)
        # Read response
        hdr = self._recv_exact(4)
        length = struct.unpack("<i", hdr)[0]
        body = self._recv_exact(length)
        _r_id, _r_type = struct.unpack("<ii", body[:8])
        if _r_id == -1:
            raise RuntimeError("RCON authentication failed")
        return body[8:-2].decode("utf-8", errors="replace")

    def _recv_exact(self, n: int) -> bytes:
        assert self.sock is not None
        buf = bytearray()
        while len(buf) < n:
            chunk = self.sock.recv(n - len(buf))
            if not chunk:
                raise ConnectionError("RCON connection closed")
            buf.extend(chunk)
        return bytes(buf)

    def cmd(self, command: str) -> str:
        return self._send(2, command)


if __name__ == "__main__":
    import sys
    with RconClient() as r:
        for c in sys.argv[1:]:
            print(f"> {c}\n{r.cmd(c)}")
