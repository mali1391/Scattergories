"""TCP client implementation used by guests to connect to a game host."""

import socket
import threading
from networking.protocol import encode, decode_line

class GameClient:
    """Manage a guest connection to the host and exchange game messages."""
    def __init__(self, host, port, code, name, on_message, on_disconnect):
        """Store connection settings and callbacks and initialize socket state."""
        self.host, self.port, self.code, self.name = host, int(port), code, name
        self.on_message, self.on_disconnect = on_message, on_disconnect
        self.sock = None
        self.running = False

    def connect(self):
        """Open the TCP connection, send the room-join request, and start the listener thread."""
        self.sock = socket.create_connection((self.host, self.port), timeout=8)
        self.sock.settimeout(None)
        self.sock.sendall(encode({"type": "join", "code": self.code, "name": self.name}))
        self.running = True
        threading.Thread(target=self._listen, daemon=True).start()

    def _listen(self):
        """Read server messages in the background and forward messages or disconnect errors."""
        try:
            f = self.sock.makefile("rb")
            first = f.readline()
            if not first:
                raise ConnectionError("اتصال قطع شد.")
            reply = decode_line(first)
            if reply.get("type") == "error":
                self.on_message(reply)
                return
            self.on_message(reply)
            for line in f:
                if line:
                    self.on_message(decode_line(line))
        except Exception as exc:
            self.on_disconnect(str(exc))
        finally:
            self.running = False

    def send(self, message):
        """Encode and send a message to the host when the connection is active."""
        if self.sock and self.running:
            self.sock.sendall(encode(message))

    def close(self):
        """Stop the listener and safely close the client socket."""
        self.running = False
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except Exception:
            pass
        try:
            self.sock.close()
        except Exception:
            pass
