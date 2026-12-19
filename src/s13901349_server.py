import socket
import time
import random
from flask import Flask, request, jsonify
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import ProcessPoolExecutor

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

def monte_carlo_pi(num_samples):
    inside = 0
    for _ in range(num_samples):
        x = random.random()
        y = random.random()
        if x*x + y*y <= 1.0:
            inside += 1
    return inside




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

    start = time.perf_counter()
    fetch_func = get_one_pi_tcp if protocol == "tcp" else get_one_pi_udp
    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        results = list(executor.map(lambda _: fetch_func(), range(concurrency)))
    valid_pis  = [val for val in (parse_pi(r) for r in results) if val is not None]
    num_valid = len(valid_pis)
    avg_pi = sum(valid_pis) / num_valid if num_valid > 0 else 0.0
    exec_time_ms = (time.perf_counter() - start) * 1000

    return jsonify({
        "protocol": protocol,
        "concurrency": concurrency,
        "num_valid_results": num_valid,
        "pi": avg_pi,
        "execution time": exec_time_ms,
    }), 200

@app.route("/pi", methods=["POST"])
def pi():
    data = request.get_json(silent=True) or {}
    if not is_valid_user(data):
        return jsonify({"error": "user info error"}), 401
    if "simulations" not in data:
        return jsonify({"error": "missing field simulations"}), 400
    simulations = data.get("simulations")
    if not (isinstance(simulations, int)
    and not isinstance(simulations, bool)
    and 100<= simulations <=100000000):
        return jsonify({"error": "invalid field simulations"}), 400
    concurrency = data.get("concurrency", 1)
    if not (isinstance(concurrency, int)
    and not isinstance(concurrency, bool)
    and 1 <= concurrency <= 8):
        return jsonify({"error": "invalid field concurrency"}), 400

    start = time.perf_counter()
    base = simulations // concurrency
    remainder = simulations % concurrency
    tasks = [base + (1 if i < remainder else 0) for i in range(concurrency)]

    with ProcessPoolExecutor(max_workers=concurrency) as executor:
        total_inside = sum(executor.map(monte_carlo_pi, tasks))

    pi_val = 4.0 * total_inside / simulations
    exec_time_ms = (time.perf_counter() - start) * 1000

    return jsonify({
        "simulations": simulations,
        "concurrency": concurrency,
        "pi": pi_val,
        "execution time": exec_time_ms
    }), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
