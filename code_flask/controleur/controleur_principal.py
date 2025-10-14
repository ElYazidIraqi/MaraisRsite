from flask import render_template, request, jsonify, session, redirect, url_for, flash


from modele.utilisateur import Utilisateur
from modele.emplacement import Emplacement
from modele.sonde import Sonde
from modele.alarme import Alarme
from modele.seuils import Seuil





class ControleurPrincipal:
    def __init__(self, appli):
        self.app = appli.app
        self.mysql = appli.mysql
        self.emplacement_model = Emplacement(self.mysql)
        self.sonde_model = Sonde(self.mysql)
        self.alarme_model = Alarme(self.mysql)
        self.seuil_model = Seuil(self.mysql)
        



        # ROUTES STANDARD

        
        self.app.add_url_rule("/", view_func=self.login)
        self.app.add_url_rule("/accueil", view_func=self.accueil)
        self.app.add_url_rule("/dashboard", view_func=self.dashboard)
        self.app.add_url_rule("/machine_dashboard", view_func=self.machine_dashboard)
        self.app.add_url_rule("/graphes", view_func=self.graphes)
        self.app.add_url_rule("/sondes", view_func=self.sondes)
        self.app.add_url_rule("/alarmes", view_func=self.alarme_dashboard)
        self.app.add_url_rule("/logout", view_func=self.logout)







        # API ROUTES
        self.app.add_url_rule("/api/salles", view_func=self.api_get_salles, methods=["GET"])

        self.app.add_url_rule("/api/emplacements", view_func=self.api_get_emplacements)
        
        self.app.add_url_rule("/api/emplacements/<type_nom>", view_func=self.api_get_emplacements_by_type)
        self.app.add_url_rule("/api/salle/ajouter", "ajouter_salle", self.ajouter_salle, methods=["POST"])
        self.app.add_url_rule("/api/salle/modifier/<int:id>", "modifier_salle", self.modifier_salle, methods=["POST", "PUT"])
        self.app.add_url_rule("/api/salle/supprimer/<int:id>", "supprimer_salle", self.supprimer_salle, methods=["POST"])


        self.app.add_url_rule("/sondes", view_func=self.sonde_dashboard)
        self.app.add_url_rule("/api/sondes", view_func=self.api_get_sondes)
        self.app.add_url_rule("/api/sonde/ajouter", view_func=self.ajouter_sonde, methods=["POST"])
        self.app.add_url_rule("/api/sonde/modifier/<int:id>", view_func=self.modifier_sonde, methods=["PUT", "POST"])
        self.app.add_url_rule("/api/sonde/supprimer/<int:id>", view_func=self.supprimer_sonde, methods=["POST"])


        self.app.add_url_rule("/graphes_sonde1", view_func=self.graphes_sonde1)
        self.app.add_url_rule("/graphes_sonde2", view_func=self.graphes_sonde2)
        self.app.add_url_rule("/graphes_sonde3", view_func=self.graphes_sonde3)


        self.app.add_url_rule("/api/alarmes", view_func=self.api_get_alarmes, methods=["GET"])
        self.app.add_url_rule("/api/alarme/ajouter", view_func=self.api_ajouter_alarme, methods=["POST"])
        self.app.add_url_rule("/api/alarme/modifier/<int:id>", view_func=self.api_modifier_alarme, methods=["PUT"])
        self.app.add_url_rule("/api/alarme/supprimer/<int:id>", view_func=self.api_supprimer_alarme, methods=["POST"])
        self.app.add_url_rule("/api/alarme/declencher/<int:id>", view_func=self.api_declencher_alarme, methods=["POST"])

        


        self.app.add_url_rule("/seuils", view_func=self.page_seuils)
        self.app.add_url_rule("/api/seuils", view_func=self.api_get_seuils)
        self.app.add_url_rule("/api/seuil/modifier/<int:id>", view_func=self.api_modifier_seuil, methods=["PUT"])







    # ---------------- AUTH ----------------
    def login(self):
        return render_template("formulaire.html")

    def login_reponse(self):
        identifiant = request.form.get("identifiant")
        mdp = request.form.get("mdp")
        return Utilisateur(self.mysql).login(identifiant, mdp)

    def logout(self):
        session.clear()
        return redirect(url_for("login"))


    def accueil(self):
        return render_template("accueil.html")

    # ---------------- PAGES ----------------
    def dashboard(self):
        if 'utilisateur_id' not in session:
            return redirect(url_for("login"))
        emplacements = self.emplacement_model.get_all_emplacements()
        return render_template("dashboard.html", Emplacements=emplacements)

    def machine_dashboard(self):
        if 'utilisateur_id' not in session:
            return redirect(url_for("login"))
        machines = self.emplacement_model.get_all_emplacements_by_type("Machine")
        return render_template("machine_dashboard.html", Emplacements=machines)

    def graphes(self):
        if 'utilisateur_id' not in session:
            return redirect(url_for("login"))
        return render_template("graphes.html")

    def sondes(self):
        if 'utilisateur_id' not in session:
            return redirect(url_for("login"))
        return render_template("sondes.html")



    # ---------------- API ----------------
    def api_get_salles(self):
        salles = self.emplacement_model.get_all_emplacements()
        return jsonify([
            {
                "id_emplacement": s["id_emplacement"],
                "nom_emplacement": s["nom_emplacement"]
            } for s in salles
        ])
    


    def api_get_emplacements_by_type(self, type_nom):
        type_nom = type_nom.capitalize()
        emplacements = self.emplacement_model.get_all_emplacements_by_type(type_nom)
        return jsonify([
            {
                "id_emplacement": e["id_emplacement"],
                "nom_emplacement": e["nom_emplacement"]
            } for e in emplacements
        ])

    def ajouter_salle(self):
        if not request.is_json:
            return jsonify({"status": "error", "message": "Contenu non JSON"}), 400

        try:
            data = request.get_json()
            nom = data.get("nom_salle")
            id_typeemplacement = data.get("id_typeemplacement")

            if not nom or not id_typeemplacement:
                return jsonify({"status": "error", "message": "Champs manquants"}), 400

            # Appel modèle
            result = self.emplacement_model.ajouter_emplacement_et_associer(nom, id_typeemplacement)

            # Ce return est ESSENTIEL
            return jsonify({"status": "success", "message": "Salle ajoutée"}), 200

        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500

    def modifier_salle(self, id):
        if not request.is_json:
            return jsonify({"status": "error", "message": "Content-Type must be application/json"}), 400

        data = request.get_json()
        nouveau_nom = data.get("nouveau_nom")

        if not nouveau_nom:
            return jsonify({"status": "error", "message": "Nouveau nom manquant"}), 400

        try:
            result = self.emplacement_model.modifier_salle(id, nouveau_nom)
            return jsonify(result)
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500

    def supprimer_salle(self, id):
        if not request.is_json:
            return jsonify({"status": "error", "message": "Content-Type must be application/json"}), 400

        try:
            result = self.emplacement_model.supprimer_salle(id)
            return jsonify(result)
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500

    # ---------------- SONDES ----------------
    def sonde_dashboard(self):
        if 'utilisateur_id' not in session:
            return redirect(url_for("login"))
        return render_template("sondes.html")


    # METHODE POUR MONTRER MES SONDE

    def api_get_sondes(self):
        sondes = self.sonde_model.get_all_sondes()
        return jsonify(sondes)

    # METHODE AJOUT SONDE

    def ajouter_sonde(self):
        if not request.is_json:
            return jsonify({"status": "error", "message": "Requête non JSON"}), 400

        data = request.get_json()
        identifiant_sonde = data.get("identifiant_sonde")
        id_emplacement = data.get("id_emplacement")

        if not identifiant_sonde or not id_emplacement:
            return jsonify({"status": "error", "message": "Champs manquants"}), 400

        try:
            result = self.sonde_model.ajouter_sonde(identifiant_sonde, id_emplacement)
            return jsonify(result)
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500


    def modifier_sonde(self, id):
        if not request.is_json:
            return jsonify({"status": "error", "message": "Requête non JSON"}), 400
        data = request.get_json()
        nouveau_nom = data.get("nouveau_nom")

        if not nouveau_nom:
            return jsonify({"status": "error", "message": "Nouveau nom vide"}), 400

        try:
            result = self.sonde_model.modifier_sonde(id, nouveau_nom)
            return jsonify(result)
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500

    def supprimer_sonde(self, id):
        try:
            result = self.sonde_model.supprimer_sonde(id)
            return jsonify(result)
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500

    def api_get_emplacements(self):
        emplacements = self.emplacement_model.get_all_emplacements_inclus()
        return jsonify([
            {
                "id_emplacement": e["id_emplacement"],
                "nom_emplacement": e["nom_emplacement"]
            } for e in emplacements
        ])



    # ---------------- graphes ----------------



    def graphes_sonde1(self):
        if 'utilisateur_id' not in session:
            return redirect(url_for("login"))
        return render_template("graphes_sonde1.html")
   
    def graphes_sonde2(self):
        if 'utilisateur_id' not in session:
            return redirect(url_for("login"))
        return render_template("graphes_sonde2.html")
    
    def graphes_sonde3(self):
        if 'utilisateur_id' not in session:
            return redirect(url_for("login"))
        return render_template("graphes_sonde3.html")



    # ---------------- Alarme ----------------


    def alarme_dashboard(self):
        if 'utilisateur_id' not in session:
            return redirect(url_for("login"))
        return render_template("alarmes.html")

    def api_get_alarmes(self):
        alarmes = self.alarme_model.get_all_alarmes()
        return jsonify(alarmes)

    def api_ajouter_alarme(self):
        data = request.get_json()
        nom = data.get("identifiant_alarme")
        id_salle = data.get("id_salle")

        if not nom or not id_salle:
            return jsonify({"status": "error", "message": "Données manquantes"}), 400

        try:
            id_salle = int(id_salle)
        except Exception:
            return jsonify({"status": "error", "message": "ID de salle invalide"}), 400

        result = self.alarme_model.ajouter_alarme(nom, id_salle)
        return jsonify(result)

    def api_modifier_alarme(self, id):
        data = request.get_json()
        nouveau_nom = data.get("nouveau_nom")
        if not nouveau_nom:
            return jsonify({"status": "error", "message": "Nom manquant"}), 400

        try:
            result = self.alarme_model.modifier_alarme(id, nouveau_nom)
            return jsonify(result)
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500

    def api_supprimer_alarme(self, id):
        try:    
            result = self.alarme_model.supprimer_alarme(id)
            return jsonify(result)
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500
        
    def api_declencher_alarme(self, id):
        try:
            commande = "on"  # Valeur par défaut
            if request.is_json:
                data = request.get_json()
                if "commande" in data:
                    commande = data["commande"]

            ok, msg = self.alarme_model.declencher_alarme(id, commande)
            if ok:
                return jsonify({"status": "success", "message": msg})
            else:
                return jsonify({"status": "error", "message": msg}), 400
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500




# ------------------- Seuils -------------------

    def page_seuils(self):
        if 'utilisateur_id' not in session:
            return redirect(url_for("login"))
        return render_template("seuils.html")

    def api_get_seuils(self):
        seuils = self.seuil_model.get_all_seuils()
        return jsonify(seuils)

    def api_modifier_seuil(self, id):
        data = request.get_json()
        correct = data.get("correct_seuil")
        limite = data.get("limite_seuil")

        if correct is None or limite is None:
            return jsonify({"status": "error", "message": "Valeurs manquantes"}), 400

        try:
            return jsonify(self.seuil_model.modifier_seuils(id, correct, limite))
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500
