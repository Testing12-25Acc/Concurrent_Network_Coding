import requests

Base_URL = "http://127.0.0.1:5000"
username = "1234"
password = "1234-pw"


def send_post(endpoint, payload):
    r = requests.post(Base_URL + endpoint, json=payload)
    return r


def test_auth_401():
    for endpoint in ("/pi", "/legacy_pi", "/statistics"):
        r = send_post(endpoint, {"username": "JamesBond", "password": "007"})
        assert r.status_code == 401
        assert r.json().get("error") == "user info error"

    print("PASS")


def test_bad_inputs_400():
    r = send_post("/pi", {"username": username, "password": password})
    assert r.status_code == 400

    r = send_post("/pi", {
        "username": username,
        "password": password,
        "simulations": 50
    })
    assert r.status_code == 400

    r = send_post("/pi", {
        "username": username,
        "password": password,
        "simulations": 1000,
        "concurrency": 9
    })
    assert r.status_code == 400

    r = send_post("/legacy_pi", {"username": username, "password": password})
    assert r.status_code == 400

    r = send_post("/legacy_pi", {
        "username": username,
        "password": password,
        "protocol": "http"
    })
    assert r.status_code == 400

    r = send_post("/legacy_pi", {
        "username": username,
        "password": password,
        "protocol": "tcp",
        "concurrency": 0
    })
    assert r.status_code == 400

    print("PASS bad inputs 400")


def test_pi_accuracy_and_speed():
    sims = 5000000
    r1 = send_post("/pi", {
        "username": username,
        "password": password,
        "simulations": sims,
        "concurrency": 1
    })
    assert r1.status_code == 200
    d1 = r1.json()
    assert abs(d1["pi"] - 3.14159) < 0.05
    t1 = d1["execution time"]

    r4 = send_post("/pi", {
        "username": username,
        "password": password,
        "simulations": sims,
        "concurrency": 4
    })
    assert r4.status_code == 200
    d4 = r4.json()
    t4 = d4["execution time"]
    print(t1, t4, d1["pi"], "PASS: pi accuracy and speed")


def test_legacy_pi():
    for proto in ("tcp", "udp"):
        r = send_post("/legacy_pi", {
            "username": username,
            "password": password,
            "protocol": proto,
            "concurrency": 4
        })
        assert r.status_code == 200
        data = r.json()
        print(proto, data["pi"], data["num_valid_results"])

    print("PASS: legacy_pi")


def test_statistics():
    r = send_post("/statistics", {"username": username, "password": password})
    assert r.status_code == 200
    stats = r.json()["statistics"]
    assert username in stats and stats[username] > 0
    print(stats, "PASS: statistics")


if __name__ == "__main__":
    test_auth_401()
    test_bad_inputs_400()
    test_pi_accuracy_and_speed()
    test_legacy_pi()
    test_statistics()