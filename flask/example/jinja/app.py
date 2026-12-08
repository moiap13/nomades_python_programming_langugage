from flask import Flask, render_template
import pandas as pd

app = Flask(__name__, template_folder="src")

@app.route("/")
def index() -> str:
  return render_template('index.html')

@app.route("/var")
def var() -> str:
  firstname: str = "Antonio"
  lastname: str = "Pisanello"

  return render_template('var.html', fn=firstname, ln=lastname)

@app.route("/var/<firstname>/<lastname>")
def var_dyn(firstname: str, lastname: str) -> str:
  return render_template('var.html', fn=firstname, ln=lastname)

@app.route("/for")
def jinja_for():
  fruits: list[str] = [
    "apple",
    "banana",
    "orange",
    "watermelon",
    "peach",
    "strawberry"
  ]

  return render_template("for.html", fruits=fruits)

@app.route("/if/<int:age>")
def _if(age: int) -> str:
  return render_template("if.html", age=age)

@app.route("/filter")
def filter() -> str:
  # Imagine some data comming from the DB
  # ...

  comments: list[str] = [
    "It's awsome",
    "Great !!!",
    "&lt;script>alert('Hacked !!!')</script>" # XSS
  ]

  return render_template("filter.html", comments=comments)

@app.route("/pd")
def _pd() -> str:
  df = pd.DataFrame({
    "name": ["Antonio", "Pascal", "Walter"],
    "age": [30, 25, 40],
    "city": ["Rome", "Berlin", "New York"]
  })

  return render_template("pandas.html", df=df.to_html())

if __name__ == '__main__':
  app.run(debug=True, host='0.0.0.0', port=8000)