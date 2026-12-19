import socket
import time
from flask import Flask, request, jsonify
from concurrent.futures import ThreadPoolExecutor

app = Flask(__name__)

def get_one_pi_tcp():
    s = socket.create_connection(("127.0.0.1", 31416))
    data = s.recv(1024)
    text = data.decode()
    s.close()
    return text

def is_valid_user(data):
    u = data.get("username")
    password = data.get("password")
    if isinstance(u, str) and len(u) == 4 and u.isdigit() and password == f"{u}-pw":
        return True
    return False

def get_one_pi_udp():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.sendto(b"pi", ("127.0.0.1", 31416))
    data, _ = s.recvfrom(1024)
    text = data.decode()
    s.close()
    return text

def parse_pi(text):
    text = text.strip()
    if text and all(ch.isdigit() or ch == "." for ch in text):
        try:
            return float(text)
        except ValueError:
            return None
    return None

@app.route("/legacy_pi", methods=["POST"])
def legacy_pi():
    data = request.get_json(silent=True) or {}
    if not is_valid_user(data):
        return jsonify({"error": "user info error"}), 401
    if "protocol" not in data:
        return jsonify({"error": "missing field protocol"}), 400
    protocol = data.get("protocol")
    if protocol not in ("tcp", "udp"):
        return jsonify({"error": "invalid field protocol"}), 400
    concurrency = data.get("concurrency", 1)
    if not (isinstance(concurrency, int) and not isinstance(concurrency, bool)
    and 1<= concurrency <= 8):
        return jsonify({"error": "invalid field concurrency"}), 400
    pi_text = get_one_pi_tcp()
    return jsonify({"result": pi_text}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
