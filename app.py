from flask import Flask, render_template
from database import initialize_db

app = Flask(__name__)

initialize_db()


@app.route("/")
def home():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
