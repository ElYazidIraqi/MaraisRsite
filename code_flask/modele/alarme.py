from modele.mqtt import MQTTClient

try:
    import MySQLdb.cursors
    DICT_CURSOR = MySQLdb.cursors.DictCursor
except ImportError:
    MySQLdb = None
    DICT_CURSOR = None


class Alarme:
    def __init__(self, mysql):
        self.mysql = mysql

    def get_all_alarmes(self):
        conn = self.mysql.connection
        cursor = conn.cursor(DICT_CURSOR)
        cursor.execute("""
            SELECT a.id_alarme, a.identifiant_alarme, e.nom_emplacement 
            FROM Alarme a 
            JOIN Emplacement e ON a.id_salle = e.id_emplacement
        """)
        result = cursor.fetchall()
        cursor.close()

        #  État simulé
        for a in result:
            a["etat"] = "off"
            if a["identifiant_alarme"].startswith("shellyplus1"):
                a["etat"] = "on"
        return result

    def ajouter_alarme(self, identifiant_alarme, id_salle):
        conn = self.mysql.connection
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO Alarme (identifiant_alarme, id_salle)
                VALUES (%s, %s)
            """, (identifiant_alarme, id_salle))
            conn.commit()
            return {"status": "success", "message": "Alarme ajoutée avec succès"}
        except Exception as e:
            conn.rollback()
            return {"status": "error", "message": str(e)}
        finally:
            cursor.close()

    def modifier_alarme(self, id, nouveau_nom):
        conn = self.mysql.connection
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE Alarme SET identifiant_alarme = %s WHERE id_alarme = %s
            """, (nouveau_nom, id))
            conn.commit()
            return {"status": "success", "message": "Nom modifié avec succès"}
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()

    def supprimer_alarme(self, id):
        conn = self.mysql.connection
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM Alarme WHERE id_alarme = %s", (id,))
            conn.commit()
            return {"status": "success", "message": "Alarme supprimée avec succès"}
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()

    def declencher_alarme(self, id, commande="on"):
        conn = self.mysql.connection
        cursor = conn.cursor(DICT_CURSOR)
        try:
            from modele.mqtt import MQTTClient  # import local pour faciliter les tests

            cursor.execute("SELECT identifiant_alarme FROM Alarme WHERE id_alarme = %s", (id,))
            result = cursor.fetchone()
            if not result:
                return False, "Alarme introuvable"

            identifiant = result["identifiant_alarme"]

            if not identifiant or not isinstance(identifiant, str):
                return False, "Identifiant MQTT invalide"

            if commande not in ["on", "off", "toggle"]:
                return False, "Commande MQTT invalide"

            mqtt = MQTTClient(
                broker="mqtt.marais2025.btssn.ovh",
                port=8883,
                username="root",
                password="hyrome49#"
            )
            mqtt.connect()
            topic = f"{identifiant}/command/switch:0"
            mqtt.publish(topic, commande)
            mqtt.disconnect()
            return True, f"Commande envoyée : {commande}"

        except Exception as e:
            return False, str(e)
        finally:
            cursor.close()
