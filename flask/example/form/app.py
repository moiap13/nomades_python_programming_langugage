from flask import Flask, render_template, request

app = Flask(__name__)

@app.route('/')
def index() -> str:  
  return render_template('index.html')

# @app.route("/login", methods=["POST"])
# def login_post() -> str:
#   return "POST"


# @app.route("/login")
# def login_get() -> str:
#   return render_template('login.html')

@app.route('/login', methods=["GET", "POST"])
def login() -> str:
  if request.method == "POST":
    # 1. Get the datas
    uid: str = request.form["uid"]
    pwd: str = request.form.get("pwd", "")

    # 2. Validate the datas
    if not uid or not pwd:
      return "Error: Please fill the form"

    print(type(uid), type(pwd))

    return f"{uid} - {pwd}"

  return render_template('login.html')
    


if __name__ == '__main__':
  app.run(host='0.0.0.0', port=8000, debug=True)