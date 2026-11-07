from flask import Flask, request
import os

app = Flask(__name__)

@app.route("/run")
def run_command():
    user_input = request.args.get("cmd", "")
    os.system(user_input)
    return "Command processed"
