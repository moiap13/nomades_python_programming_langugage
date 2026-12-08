from flask import Flask

app = Flask(__name__)


@app.route("/")
def index() -> str:
    return "<p>Hello from PPL 2026 4T</p>"


@app.route("/antonio")
def antonio() -> str:
    return "<p>Hello Antonio's class</p>"


@app.route("/login")  # -> endpoint
def login() -> str:  # -> python function name
    return "login"

# @app.route('/hello/<name>')
# def hello(name: str) -> str:
#     print(type(name))
#     return f"<h1>Hello, {name}</h1>"

@app.route('/hello/<int:age>')
def hello_age(age: int) -> str:
    print(type(age))

    if age >= 18:
      return f"<h1>You are allowed to vote</h1>"
    return f"<h1>You are not  allowed to vote</h1>"
    


if __name__ == "__main__":
    app.run(debug=True, port=8000, host="0.0.0.0")
