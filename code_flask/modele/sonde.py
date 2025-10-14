try:
    import MySQLdb.cursors
    DICT_CURSOR = MySQLdb.cursors.DictCursor
except ImportError:
    MySQLdb = None
    DICT_CURSOR = None


class Sonde:
    def __init__(self, mysql):
        self.mysql = mysql


    def get_all_sondes(self):
        conn = self.mysql.connection
        cursor = conn.cursor(DICT_CURSOR)
                
        # REQUETE READ POUR LIRE LES DONNEES DE LA TABLE SONDE ET EMPLACEMENT
        cursor.execute("""
            SELECT id_sonde, identifiant_sonde, nom_emplacement
            FROM Sonde NATURAL JOIN Emplacement
        """)
        results = cursor.fetchall()
        cursor.close()
        return results

    def ajouter_sonde(self, identifiant_sonde, id_emplacement):
        conn = self.mysql.connection
        cursor = conn.cursor()
        
        # REQUETE CREATE POUR INSERER UNE NOUVELLE SONDE
        try:
            cursor.execute("""
                INSERT INTO Sonde (identifiant_sonde, id_emplacement)
                VALUES (%s, %s)
            """, (identifiant_sonde, id_emplacement))
            conn.commit()
            return {"status": "success", "message": "Sonde ajoutée avec succès"}
        except Exception as e:
            conn.rollback()
            return {"status": "error", "message": str(e)}
        finally:
            cursor.close()

    def modifier_sonde(self, id, nouveau_nom):
        conn = self.mysql.connection
        cursor = conn.cursor()

        # REQUETE UPDATE POUR MODIFIER LE NOM DE LA SONDE  
        try:
            cursor.execute("""
                UPDATE Sonde
                SET identifiant_sonde = %s
                WHERE id_sonde = %s
            """, (nouveau_nom, id))
            conn.commit()
            return {"status": "success", "message": "Nom modifié avec succès"}
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()

    def supprimer_sonde(self, id):
        conn = self.mysql.connection
        cursor = conn.cursor()

        # REQUETE DELETE POUR SUPPRIMER UNE SONDE DE LA TABLE DE DONNEES
        try:
            cursor.execute("DELETE FROM Sonde WHERE id_sonde = %s", (id,))
            conn.commit()
            return {"status": "success", "message": "Sonde supprimée avec succès"}
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
