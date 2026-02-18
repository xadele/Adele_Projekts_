from flask import Flask, render_template, request, redirect
import sqlite3
import requests

# Flask lietotnes inicializācija
app = Flask(__name__)

# Datubāzes faila atrašanās vieta
DATABASE = "./database.db"


def get_db():
    # Izveido savienojumu ar SQLite datubāzi.
    # row_factory ļauj piekļūt kolonnām pēc nosaukuma.
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def home():
    # Sākumlapa ielādē valstu datus no REST Countries API un sakārto tos alfabētiski pēc nosaukuma.
    response = requests.get(
        "https://restcountries.com/v3.1/all?fields=name,flags,languages,capital,region,population,area"
    )
    countries = response.json()

    # Sakārto valstis pēc nosaukuma
    countries.sort(key=lambda x: x['name']['common'])

    return render_template("home.html", countries=countries)


@app.route("/index")
def index():
    # Jauna projekta forma.
    # Ielādē valodas no datubāzes izvēlnes laukam.
    conn = get_db()
    languages = conn.execute("SELECT * FROM languages").fetchall()
    conn.close()
    return render_template("index.html", languages=languages)


@app.route("/add", methods=["POST"])
def add():
    # Pievieno jaunu projektu datubāzē, izmantojot formā ievadītos datus.
    client = request.form.get("client")
    source = request.form.get("source")
    target = request.form.get("target")
    custom_source = request.form.get("custom_source")
    custom_target = request.form.get("custom_target")
    price = request.form.get("price")
    start = request.form.get("start")
    end = request.form.get("end")

    conn = get_db()
    conn.execute("""
        INSERT INTO projects 
        (client_name, source_language_id, target_language_id, 
         custom_source, custom_target, price, start_date, end_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)""", (client, source, target, custom_source, custom_target, price, start, end))

    conn.commit()
    conn.close()

    return redirect("/projects")


@app.route("/projects")
def projects():
    # Parāda visu projektu sarakstu un aprēķina: kopējo summu, aktīvo projektu skaitu, pabeigto projektu summu.
    conn = get_db()

    # Apvieno projektu un valodu tabulas
    projects = conn.execute("""
        SELECT p.*, 
               ls.name AS source_name,
               lt.name AS target_name
        FROM projects p
        LEFT JOIN languages ls ON p.source_language_id = ls.id
        LEFT JOIN languages lt ON p.target_language_id = lt.id""").fetchall()

    # Finanšu un statistikas aprēķini
    total_sum = conn.execute("SELECT SUM(price) FROM projects").fetchone()[0] or 0
    total_sum = round(total_sum, 2)

    active = conn.execute(
        "SELECT COUNT(*) FROM projects WHERE completed=0").fetchone()[0]

    completed_sum = conn.execute(
        "SELECT SUM(price) FROM projects WHERE completed=1").fetchone()[0] or 0
    completed_sum = round(completed_sum, 2)

    conn.close()

    return render_template(
        "projects.html",
        projects=projects,
        total_sum=total_sum,
        active=active,
        completed_sum=completed_sum
    )


@app.route("/complete/<int:id>", methods=["POST"])
def complete(id):
    # Maina projekta statusu (pabeigts / nepabeigts).
    conn = get_db()
    conn.execute("UPDATE projects SET completed=NOT completed WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/projects")


@app.route("/delete/<int:id>")
def delete(id):
    # Dzēš projektu no datubāzes.
    conn = get_db()
    conn.execute("DELETE FROM projects WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/projects")


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    # Ļauj rediģēt projekta klienta vārdu un cenu.
    conn = get_db()

    if request.method == "POST":
        client = request.form.get("client")
        price = request.form.get("price")

        conn.execute(
            "UPDATE projects SET client_name=?, price=? WHERE id=?",
            (client, price, id)
        )
        conn.commit()
        conn.close()
        return redirect("/projects")

    project = conn.execute(
        "SELECT * FROM projects WHERE id=?",
        (id,)
    ).fetchone()

    conn.close()
    return render_template("edit.html", project=project)


if __name__ == "__main__":
    app.run(debug=True)
