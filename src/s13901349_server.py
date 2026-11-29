import socket
from flask import Flask, request, jsonify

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

@app.route("/legacy_pi", methods=["POST"])
def legacy_pi():
    data = request.get_json(silent=True) or {}
    if not is_valid_user(data):
        return jsonify({"error": "user info error"}), 401
    pi_text = get_one_pi_tcp()
    return jsonify({"result": pi_text}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
