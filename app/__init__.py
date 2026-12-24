from flask import Flask, jsonify

from .calculator import add

app = Flask(__name__)


@app.get("/health")
def health():
    return jsonify(status="ok")

@app.get("/status")
def status():
    return jsonify(status="active")


@app.get("/add/<int:a>/<int:b>")
def add_route(a, b):
    return jsonify(result=add(a, b))