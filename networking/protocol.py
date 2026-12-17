import json

def encode(message):
    return (json.dumps(message, ensure_ascii=False) + "\n").encode("utf-8")

def decode_line(line):
    return json.loads(line.decode("utf-8"))
