from flask import Flask
from controleur.controleur_principal import ControleurPrincipal
from flask_mysqldb import MySQL

class Application:
    """
    Point d'entrée principal de l'application Flask
    - Initialise Flask, MySQL
    - Instancie le contrôleur principal
    - Crée les routes principales
    - Lance le serveur
    """
    def __init__(self):
        # Initialisation des chemins pour les templates et les fichiers statiques
        template_dir = "../templates"
        static_dir = "../static"

        # Création de l'application Flask
        self.app = Flask(
            __name__,
            template_folder=template_dir,
            static_folder=static_dir,
            instance_relative_config=True
        )

        # Clé secrète pour les sessions
        self.app.secret_key = 'une_cle_ultra_secrete_que_personne_ne_connait'

        # Chargement de la configuration (MySQL, etc.)
        self.app.config.from_pyfile("config.cfg")

        # Initialisation de MySQL
        self.mysql = MySQL(self.app)

        # Instanciation du contrôleur principal, qui enregistre ses propres routes
        self.cp = ControleurPrincipal(self)

        # Ajout de routes locales (si besoin en dehors du contrôleur)
        self.__routage()

    def __routage(self):
  
        self.app.add_url_rule("/", view_func=self.cp.login)
        self.app.add_url_rule("/reponse_formulaire", view_func=self.cp.login_reponse, methods=["POST"])

    def run(self):
        """
        Lancement du serveur Flask
        """
        self.app.run(host="0.0.0.0", port=5000, debug=True)

# Permet d'exécuter le serveur si on lance ce fichier directement
if __name__ == "__main__":
    app = Application()
    app.run()
