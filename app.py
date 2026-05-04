from flask import Flask, render_template, request, redirect, session, url_for, flash
import mysql.connector
import json
import hashlib

app = Flask(__name__)
app.secret_key = "secret_key_siaka"  # à sécuriser plus tard

# 🔹 Charger config.json
with open("config.json") as f:
    config = json.load(f)

# 🔹 Connexion DB
def get_db_connection():
    return mysql.connector.connect(
        host=config["host"],
        user=config["user"],
        password=config["password"],
        database=config["database"]
    )

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT * FROM utilisateur WHERE email = %s", (email,))
        user = cursor.fetchone()

        if user:
            if hash_password(password) == user["password"]:
                session["user"] = user["username"]
                session["role"] = user["role"]
                return redirect("/dashboard")

        return "Identifiants incorrects ❌"

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")

    conn = get_db_connection()
    cursor = conn.cursor()

    # Comptage des données
    cursor.execute("SELECT COUNT(*) FROM client")
    nb_clients = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM pisteur")
    nb_pisteurs = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM zone")
    nb_zones = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM camion")
    nb_camions = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM campagne")
    nb_campagnes = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM produit")
    nb_produits = cursor.fetchone()[0]

    return render_template(
        "dashboard.html",
        user=session["user"],
        role=session["role"],
        nb_clients=nb_clients,
        nb_pisteurs=nb_pisteurs,
        nb_zones=nb_zones,
        nb_camions=nb_camions,
        nb_campagnes=nb_campagnes,
        nb_produits=nb_produits
    )
#----------------------------------------------------------------
# Routes clients
#----------------------------------------------------------------
@app.route("/clients")
def clients():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM client")
    data = cursor.fetchall()

    return render_template("clients.html",clients=data,user=session["user"],
        role=session["role"])
@app.route("/clients/add", methods=["POST"])
def add_client():
    nom = request.form["nom"]
    contact = request.form["contact"]
    localisation = request.form["localisation"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO client (contact, nom, localisation) VALUES (%s, %s, %s)",
        (contact, nom, localisation)
    )

    conn.commit()
    return redirect("/clients")
@app.route("/clients/delete/<int:id>", methods=["POST"])
def delete_client(id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM client WHERE id = %s", (id,))

    conn.commit()
    flash("Client supprimé avec succès ✅", "success")
    return redirect("/clients")
@app.route("/clients/edit/<int:id>", methods=["GET"])
def edit_client(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM client WHERE id = %s", (id,))
    client = cursor.fetchone()

    return render_template("edit_client.html", client=client)
@app.route("/clients/update/<int:id>", methods=["POST"])
def update_client(id):
    nom = request.form["nom"]
    contact = request.form["contact"]
    localisation = request.form["localisation"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE client 
        SET nom = %s, contact = %s, localisation = %s
        WHERE id = %s
    """, (nom, contact, localisation, id))

    conn.commit()
    flash("Client modifié avec succès ✅", "success")
    return redirect("/clients")
@app.route("/clients/select/<string:nom>", methods=["GET"])
def select_client(nom):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM fiche_client WHERE client = %s", (nom,))
    client = cursor.fetchall()

    return render_template("select_client.html",nom_client = nom, client_select=client, user=session["user"],
        role=session["role"])
@app.route("/clientS/<nom>")
def voir_client(nom):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM fiche_client WHERE client = %s", (nom,))
    client = cursor.fetchall()

    return render_template(
        "select_client.html",
        nom_client=nom,
        client_select=client,
        user=session["user"],
        role=session["role"]
    )
@app.route("/clients/delete_fiche/<int:id>", methods=["POST"])
def delete_client_fiche(id):
    if "user" not in session:
        return redirect("/")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT client FROM fiche_client WHERE id = %s", (id,))
    result = cursor.fetchone()

    if result is None:
        return "Fiche introuvable", 404

    client_nom = result[0]

    cursor.execute("DELETE FROM fiche_client WHERE id = %s", (id,))
    conn.commit()
    
    cursor.close()
    conn.close()
    flash("Fiche Client supprimée avec succès ✅", "success")
    return redirect(url_for("voir_client", nom=client_nom))
@app.route("/clients/edit_fiche/<int:id>", methods=["GET"])
def edit_fiche_client(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM fiche_client WHERE id = %s", (id,))
    client = cursor.fetchone()

    return render_template("edit_fiche_client.html", client=client)
@app.route("/clients/update_fiche/<int:id>", methods=["POST"])
def update_fiche_client(id):
    nom = request.form["nom"]
    contact = request.form["contact"]
    localisation = request.form["localisation"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT client FROM fiche_client WHERE id = %s", (id,))
    result = cursor.fetchone()

    if result is None:
        return "Fiche introuvable", 404

    client_nom = result[0]
    cursor.execute("""
        UPDATE fiche_client 
        SET nom = %s, contact = %s, localisation = %s
        WHERE id = %s
    """, (nom, contact, localisation, id))

    conn.commit()
    flash("Fiche Client modifiée avec succès ✅", "success")
    return redirect(url_for("voir_client", nom=client_nom))
#----------------------------------------------------------------
# Routes pisteurs
#------------------------------------------------------------------------
@app.route("/pisteurs")
def pisteurs():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM pisteur")
    data = cursor.fetchall()

    return render_template("pisteurs.html", pisteurs=data, user=session["user"],role=session["role"])
@app.route("/pisteurs/add", methods=["POST"])
def add_pisteur():
    nom = request.form["nom"]
    zone = request.form["zone"]
    contact = request.form["contact"]
    campagne = request.form["campagne"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO pisteur (nom, contact, campagne, zone) VALUES (%s, %s, %s, %s)",
        (nom, contact, campagne, zone)
    )

    conn.commit()
    return redirect("/pisteurs")
@app.route("/pisteurs/delete/<int:id>", methods=["POST"])
def delete_pisteur(id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM pisteur WHERE id = %s", (id,))

    conn.commit()
    flash("Pisteur supprimé avec succès ✅", "success")
    return redirect("/pisteurs")
@app.route("/pisteurs/edit/<int:id>", methods=["GET"])
def edit_pisteur(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM pisteur WHERE id = %s", (id,))
    pisteur = cursor.fetchone()

    return render_template("edit_pisteur.html", pisteur=pisteur)
@app.route("/pisteurs/update/<int:id>", methods=["POST"])
def update_pisteur(id):
    nom = request.form["nom"]
    zone = request.form["zone"]
    contact = request.form["contact"]
    campagne = request.form["campagne"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE pisteur 
        SET nom = %s, zone = %s, contact = %s, campagne = %s
        WHERE id = %s
    """, (nom, zone, contact, campagne, id))

    conn.commit()
    flash("Pisteur modifié avec succès ✅", "success")
    return redirect("/pisteurs")
@app.route("/pisteurs/select/<string:nom>", methods=["GET"])
def select_pisteur(nom):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM fiche_pisteur WHERE pisteur = %s", (nom,))
    pisteur = cursor.fetchall()

    return render_template("select_pisteur.html",nom_pisteur = nom, pisteur_select=pisteur, user=session["user"],
        role=session["role"])
@app.route("/pisteurs/<nom>")
def voir_pisteur(nom):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM fiche_pisteur WHERE pisteur = %s", (nom,))
    pisteur = cursor.fetchall()

    return render_template(
        "select_pisteur.html",
        nom_pisteur=nom,
        pisteur_select=pisteur,
        user=session["user"],
        role=session["role"]
    )
@app.route("/pisteurs/delete_fiche/<int:id>", methods=["POST"])
def delete_pisteur_fiche(id):
    if "user" not in session:
        return redirect("/")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT pisteur FROM fiche_pisteur WHERE id = %s", (id,))
    result = cursor.fetchone()

    if result is None:
        return "Fiche introuvable", 404

    pisteur_nom = result[0]

    cursor.execute("DELETE FROM fiche_pisteur WHERE id = %s", (id,))
    conn.commit()

    cursor.close()
    conn.close()
    flash("Fiche Pisteur supprimée avec succès ✅", "success")
    return redirect(url_for("voir_pisteur", nom=pisteur_nom))
@app.route("/pisteurs/edit_fiche/<int:id>", methods=["GET"])
def edit_fiche_pisteur(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM fiche_pisteur WHERE id = %s", (id,))
    pisteur = cursor.fetchone()

    return render_template("edit_fiche_pisteur.html", pisteur=pisteur)
@app.route("/pisteurs/update_fiche/<int:id>", methods=["POST"])
def update_fiche_pisteur(id):
    nom = request.form["nom"]
    zone = request.form["zone"]
    contact = request.form["contact"]
    campagne = request.form["campagne"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT pisteur FROM fiche_pisteur WHERE id = %s", (id,))
    result = cursor.fetchone()

    if result is None:
        return "Fiche introuvable", 404

    pisteur_nom = result[0]
    cursor.execute("""
        UPDATE fiche_pisteur 
        SET nom = %s, zone = %s, contact = %s, campagne = %s
        WHERE id = %s
    """, (nom, zone, contact, campagne, id))

    conn.commit()
    flash("Fiche Pisteur modifiée avec succès ✅", "success")
    return redirect(url_for("voir_pisteur", nom=pisteur_nom))
#----------------------------------------------------------------
# Routes Camions
#----------------------------------------------------------------
@app.route("/camions")
def camions():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM camion")
    data = cursor.fetchall()

    return render_template("camions.html", camions=data, user=session["user"],
        role=session["role"])
@app.route("/camions/add", methods=["POST"])
def add_camion():
    numero = request.form["numero"]
    depart = request.form["date_depart"]
    retour = request.form["date_retour"]
    destination = request.form["destination"]
    usager = request.form["usager"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO camion (numero, date_depart, date_retour, destination, usager) VALUES (%s, %s, %s, %s, %s)",
        (numero, depart, retour, destination, usager)
    )

    conn.commit()
    return redirect("/camions")
@app.route("/camions/delete/<int:id>", methods=["POST"])
def delete_camion(id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM camion WHERE id = %s", (id,))

    conn.commit()
    flash("Camion supprimé avec succès ✅", "success")
    return redirect("/camions")
@app.route("/camions/edit/<int:id>", methods=["GET"])
def edit_camion(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM camion WHERE id = %s", (id,))
    camion = cursor.fetchone()

    return render_template("edit_camion.html", camion=camion)
@app.route("/camions/update/<int:id>", methods=["POST"])
def update_camion(id):
    numero = request.form["numero"]
    date_depart = request.form["date_depart"]
    date_retour = request.form["date_retour"]
    destination = request.form["destination"]
    usager = request.form["usager"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE camion 
        SET numero = %s, date_depart = %s, date_retour = %s, destination = %s, usager = %s
        WHERE id = %s
    """, (numero, date_depart, date_retour, destination, usager, id))

    conn.commit()
    flash("Camion modifié avec succès ✅", "success")
    return redirect("/camions")
#-----------------------------------------------------------------------
# Routes Zones
#------------------------------------------------------------------------
@app.route("/zones")
def zones():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM zone")
    data = cursor.fetchall()

    return render_template("zones.html", zones=data, user=session["user"],
        role=session["role"])
@app.route("/zones/add", methods=["POST"])
def add_zone():
    nom = request.form["nom"]
    nombre_pisteur = request.form["nombre_pisteur"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO zone (nom, nombre_pisteur) VALUES (%s, %s)",
        (nom, nombre_pisteur)
    )
    conn.commit()
    return redirect("/zones")
@app.route("/zones/delete/<int:id>", methods=["POST"])
def delete_zone(id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM zone WHERE id = %s", (id,))

    conn.commit()
    flash("Zone supprimée avec succès ✅", "success")
    return redirect("/zones")
@app.route("/zones/edit/<int:id>", methods=["GET"])
def edit_zone(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM zone WHERE id = %s", (id,))
    zone = cursor.fetchone()

    return render_template("edit_zone.html", zone=zone)
@app.route("/zones/update/<int:id>", methods=["POST"])
def update_zone(id):
    nom = request.form["nom"]
    nombre_pisteur = request.form["nombre_pisteur"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE zone 
        SET nom = %s, nombre_pisteur = %s
        WHERE id = %s
    """, (nom, nombre_pisteur, id))

    conn.commit()
    flash("Zone modifiée avec succès ✅", "success")
    return redirect("/zones")
#----------------------------------------------------------------
# Routes Produits
#----------------------------------------------------------------
@app.route("/produits")
def produits():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM produit")
    data = cursor.fetchall()

    return render_template("produits.html", produits=data, user=session["user"],
        role=session["role"])
@app.route("/produits/add", methods=["POST"])
def add_produit():
    nom = request.form["nom"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO produit (nom) VALUES (%s)",
        (nom,)
    )
    conn.commit()
    return redirect("/produits")
@app.route("/produits/delete/<int:id>", methods=["POST"])
def delete_produit(id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM produit WHERE id = %s", (id,))

    conn.commit()
    flash("Produit supprimé avec succès ✅", "success")
    return redirect("/produits")
@app.route("/produits/edit/<int:id>", methods=["GET"])
def edit_produit(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM produit WHERE id = %s", (id,))
    produit = cursor.fetchone()

    return render_template("edit_produit.html", produit=produit)
@app.route("/produits/update/<int:id>", methods=["POST"])
def update_produit(id):
    nom = request.form["nom"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE produit 
        SET nom = %s
        WHERE id = %s
    """, (nom, id))

    conn.commit()
    flash("Produit modifié avec succès ✅", "success")
    return redirect("/produits")
#----------------------------------------------------------------
# Routes campagnes
#----------------------------------------------------------------
@app.route("/campagnes")
def campagnes():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM campagne")
    data = cursor.fetchall()

    return render_template("campagnes.html", campagnes=data, user=session["user"],
        role=session["role"])
@app.route("/campagnes/add", methods=["POST"])
def add_campagne():
    nom = request.form["nom"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO campagne (nom) VALUES (%s)",
        (nom,)
    )
    conn.commit()
    return redirect("/campagnes")
@app.route("/campagnes/delete/<int:id>", methods=["POST"])
def delete_campagne(id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM campagne WHERE id = %s", (id,))

    conn.commit()
    flash("Campagne supprimée avec succès ✅", "success")
    return redirect("/campagnes")
@app.route("/campagnes/edit/<int:id>", methods=["GET"])
def edit_campagne(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM campagne WHERE id = %s", (id,))
    campagne = cursor.fetchone()

    return render_template("edit_campagnes.html", campagne=campagne)
@app.route("/campagnes/update/<int:id>", methods=["POST"])
def update_campagne(id):
    nom = request.form["nom"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE campagne 
        SET nom = %s
        WHERE id = %s
    """, (nom, id))

    conn.commit()
    flash("Campagne modifiée avec succès ✅", "success")
    return redirect("/campagnes")
#----------------------------------------------------------------
# routes settings
#----------------------------------------------------------------
@app.route("/settings")
def settings():
    if "user" not in session:
        return redirect("/")

    conn = get_db_connection()
    cursor = conn.cursor()

    return render_template(
        "settings.html",
        user=session["user"],
        role=session["role"]
    )
#----------------------------------------------------------------
# Routes clients statistiques
#----------------------------------------------------------------
@app.route("/clients-statistiques")
def statistiques_clients():
    if "user" not in session:
        return redirect("/")

    conn = get_db_connection()
    cursor = conn.cursor()

    return render_template(
        "clients-statistiques.html",
        user=session["user"],
        role=session["role"]
    )
#----------------------------------------------------------------
# Routes pisteurs statistiques
#----------------------------------------------------------------
@app.route("/pisteurs-statistiques")
def statistiques_pisteurs():
    if "user" not in session:
        return redirect("/")

    conn = get_db_connection()
    cursor = conn.cursor()

    return render_template(
        "pisteurs-statistiques.html",
        user=session["user"],
        role=session["role"]
    )
#----------------------------------------------------------------
# Pour lancer l'app
#----------------------------------------------------------------
import os

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
#if __name__ == "__main__":
 #   app.run(debug=True)