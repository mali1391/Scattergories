"""TCP host implementation used to manage guest connections in a room."""

import socket
import threading
from networking.protocol import encode, decode_line

class HostServer:
    """Accept guest connections and relay game messages for the room host."""
    def __init__(self, room_code, on_message, on_status, port=45821):
        """Initialize room settings, callbacks, client storage, and thread synchronization."""
        self.room_code = room_code
        self.on_message = on_message
        self.on_status = on_status
        self.port = port
        self.server = None
        self.clients = {}
        self.lock = threading.Lock()
        self.running = False

    def start(self):
        """Bind and listen on the configured TCP port, then start accepting guests."""
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server.bind(("0.0.0.0", self.port))
        self.server.listen(8)
        self.running = True
        threading.Thread(target=self._accept, daemon=True).start()

    def _accept(self):
        """Accept incoming TCP connections and give each connection its own handler thread."""
        while self.running:
            try:
                sock, addr = self.server.accept()
                threading.Thread(target=self._client, args=(sock, addr), daemon=True).start()
            except OSError:
                break

    def _client(self, sock, addr):
        """Authenticate a joining guest, process its messages, and clean up on disconnect."""
        player_id = None
        file = sock.makefile("rb")
        try:
            first = file.readline()
            if not first:
                return
            hello = decode_line(first)
            if hello.get("type") != "join" or hello.get("code") != self.room_code:
                sock.sendall(encode({"type": "error", "message": "کد اتاق اشتباه است."}))
                return
            name = str(hello.get("name", "بازیکن")).strip()[:24] or "بازیکن"
            player_id = f"{addr[0]}:{addr[1]}"
            with self.lock:
                if len(self.clients) >= 5:
                    sock.sendall(encode({"type": "error", "message": "ظرفیت اتاق تکمیل است."}))
                    return
                self.clients[player_id] = {"socket": sock, "name": name, "addr": addr}
            sock.sendall(encode({"type": "joined", "player_id": player_id}))
            self.on_status()
            self.on_message({"type": "player_joined", "player_id": player_id, "name": name})
            for line in file:
                if not line:
                    break
                msg = decode_line(line)
                msg["player_id"] = player_id
                msg["name"] = name
                self.on_message(msg)
        except Exception:
            pass
        finally:
            if player_id:
                with self.lock:
                    self.clients.pop(player_id, None)
                self.on_message({"type": "player_left", "player_id": player_id})
                self.on_status()
            try:
                sock.close()
            except OSError:
                pass

    def broadcast(self, message):
        """Send one encoded message to every currently connected guest."""
        payload = encode(message)
        with self.lock:
            clients = list(self.clients.items())
        dead = []
        for pid, item in clients:
            try:
                item["socket"].sendall(payload)
            except OSError:
                dead.append(pid)
        for pid in dead:
            with self.lock:
                self.clients.pop(pid, None)

    def send_to(self, player_id, message):
        """Send one encoded message to a specific connected guest."""
        with self.lock:
            item = self.clients.get(player_id)
        if item:
            try:
                item["socket"].sendall(encode(message))
            except OSError:
                pass

    def get_players(self):
        """Return a snapshot of the IDs and names of connected guests."""
        with self.lock:
            return [{"id": pid, "name": item["name"]} for pid, item in self.clients.items()]

    def stop(self):
        """Stop accepting connections and close all connected guest sockets."""
        self.running = False
        try:
            self.server.close()
        except Exception:
            pass
        with self.lock:
            clients = list(self.clients.values())
            self.clients.clear()
        for item in clients:
            try:
                item["socket"].close()
            except OSError:
                pass
