"""JSON message encoding and decoding helpers for the TCP connection."""

import json

def encode(message):
    """Serialize a message as UTF-8 JSON followed by a newline for TCP framing."""
    return (json.dumps(message, ensure_ascii=False) + "\n").encode("utf-8")

def decode_line(line):
    """Decode one newline-delimited UTF-8 JSON message into a Python object."""
    return json.loads(line.decode("utf-8"))
