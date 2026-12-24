from flask import Flask, jsonify
import os

from .calculator import add

app = Flask(__name__)


@app.get("/health")
def health():
    return jsonify(status="ok")

@app.get("/version")
def version():
    return jsonify(commit=os.environ.get("RENDER_GIT_COMMIT", "unknown"))

@app.get("/status")
def status():
    return jsonify(status="active")


@app.get("/add/<int:a>/<int:b>")
def add_route(a, b):
    return jsonify(result=add(a, b))