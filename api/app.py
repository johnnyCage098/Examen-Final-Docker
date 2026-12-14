import os
import socket
import redis
from flask import Flask, jsonify

app = Flask(__name__)

db = redis.Redis(
    host="redis",
    port=6379,
    password=os.environ["REDIS_PASSWORD"],
    decode_responses=True,
    socket_connect_timeout=2,
    socket_timeout=2
)

@app.route("/")
def inicio():
    visitas = db.incr("visitas")

    return jsonify({
        "proyecto": "Examen Final Docker",
        "hostname": socket.gethostname(),
        "visitas": visitas
    })

@app.route("/health")
def health():
    try:
        db.ping()
        return jsonify({"status": "ok"}), 200
    except redis.RedisError:
        return jsonify({"status": "error"}), 503

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)