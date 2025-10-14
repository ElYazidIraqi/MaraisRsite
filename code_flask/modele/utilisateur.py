from flask import redirect, url_for, flash, session

try:
    import MySQLdb.cursors
    DICT_CURSOR = MySQLdb.cursors.DictCursor
except ImportError:
    MySQLdb = None
    DICT_CURSOR = None  # utilisé seulement si on veut mocker

class Utilisateur:
    def __init__(self, mysql):
        self.mysqlLoc = mysql

    def login(self, identifiant, mdp):
        conn = self.mysqlLoc.connection
        cursor = conn.cursor(DICT_CURSOR)  # <- ici on utilise la variable DICT_CURSOR

        requete = "SELECT * FROM Utilisateur WHERE identifiant_utilisateur = %s AND mdp_utilisateur = %s"
        cursor.execute(requete, (identifiant, mdp))

        utilisateur = cursor.fetchone()
        cursor.close()

        if utilisateur:
            session['utilisateur_id'] = utilisateur['id_connexion']
            return redirect(url_for("dashboard"))
        else:
            flash("Identifiants incorrects. Veuillez réessayer.")
            return redirect(url_for("login"))
