from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "foodiehub"


def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        email TEXT UNIQUE,
        password TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        item TEXT,
        price INTEGER,
        address TEXT,
        payment TEXT
    )
    """)

    conn.commit()
    conn.close()


create_tables()

restaurants = [
    {"id": 1, "name": "Pizza Palace", "cuisine": "Italian", "address": "Model Town"},
    {"id": 2, "name": "Burger Hub", "cuisine": "Fast Food", "address": "City Center"},
    {"id": 3, "name": "Punjabi Dhaba", "cuisine": "North Indian", "address": "Bus Stand"}
]

menus = {
    1: [
        {"item": "Margherita Pizza", "price": 299},
        {"item": "Farmhouse Pizza", "price": 399}
    ],
    2: [
        {"item": "Cheese Burger", "price": 199},
        {"item": "French Fries", "price": 99}
    ],
    3: [
        {"item": "Butter Chicken", "price": 349},
        {"item": "Butter Naan", "price": 50}
    ]
}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/restaurants")
def show_restaurants():
    return render_template("restaurants.html", restaurants=restaurants)


@app.route("/menu/<int:id>")
def menu(id):
    return render_template("menu.html", items=menus[id], rid=id)


@app.route("/add/<int:rid>/<item>/<int:price>")
def add_to_cart(rid, item, price):
    cart = session.get("cart", [])
    cart.append({"item": item, "price": price})
    session["cart"] = cart
    return redirect(f"/menu/{rid}")


@app.route("/cart")
def cart():
    cart = session.get("cart", [])
    total = sum(item["price"] for item in cart)
    return render_template("cart.html", cart=cart, total=total)


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()

        try:
            conn.execute(
                "INSERT INTO users(username,email,password) VALUES(?,?,?)",
                (username, email, password)
            )
            conn.commit()

        except sqlite3.IntegrityError:
            conn.close()
            return "Email already registered. Please login."

        conn.close()

        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()

        user = conn.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        ).fetchone()

        conn.close()

        if user:
            session["user"] = user["username"]
            return redirect("/")

        return "Invalid email or password."

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.route("/checkout", methods=["GET", "POST"])
def checkout():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        address = request.form["address"]
        payment = request.form["payment"]

        cart = session.get("cart", [])

        conn = get_db()

        for item in cart:

            conn.execute(
                "INSERT INTO orders(username,item,price,address,payment) VALUES(?,?,?,?,?)",
                (
                    session["user"],
                    item["item"],
                    item["price"],
                    address,
                    payment
                )
            )

        conn.commit()
        conn.close()

        session["cart"] = []

        return redirect("/orders")

    return render_template("checkout.html")


@app.route("/orders")
def orders():

    if "user" not in session:
        return redirect("/login")

    conn = get_db()

    data = conn.execute(
        "SELECT * FROM orders WHERE username=?",
        (session["user"],)
    ).fetchall()

    conn.close()

    return render_template("orders.html", orders=data)


if __name__ == "__main__":
    app.run(debug=True)