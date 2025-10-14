try:
    import MySQLdb.cursors
    DICT_CURSOR = MySQLdb.cursors.DictCursor
except ImportError:
    MySQLdb = None
    DICT_CURSOR = None

class Emplacement:
    def __init__(self, mysql):
        self.mysqlLoc = mysql

    def get_all_emplacements(self): 
        conn = self.mysqlLoc.connection
        cursor = conn.cursor(DICT_CURSOR)
        cursor.execute("""
            SELECT E.id_emplacement, E.nom_emplacement
            FROM Emplacement E
            JOIN TypeEmplacement T ON E.id_typeEmplacement = T.id_typeEmplacement
            WHERE T.nom_typeemplacement = 'Salle';
        """)
        results = cursor.fetchall()
        cursor.close()
        return results

    def get_all_emplacements_by_type(self, type_nom):
        conn = self.mysqlLoc.connection
        cursor = conn.cursor(DICT_CURSOR)

        cursor.execute("""
            SELECT E.id_emplacement, E.nom_emplacement
            FROM Emplacement E
            JOIN TypeEmplacement T ON E.id_typeEmplacement = T.id_typeEmplacement
            WHERE T.nom_typeemplacement = %s;
        """, (type_nom,))
        results = cursor.fetchall()
        cursor.close()
        return results

    def ajouter_emplacement_et_associer(self, nom, id_typeemplacement):
        conn = self.mysqlLoc.connection
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO Emplacement (nom_emplacement, id_typeEmplacement)
                VALUES (%s, %s)
            """, (nom, id_typeemplacement))
            conn.commit()
            id_emplacement = cursor.lastrowid

            cursor.execute("""  
                SELECT nom_typeemplacement FROM TypeEmplacement
                WHERE id_typeEmplacement = %s
            """, (id_typeemplacement,))
            result = cursor.fetchone()

            if not result:
                raise Exception("TypeEmplacement introuvable")

            nom_type = result[0].strip().lower()

            if nom_type == "salle":
                cursor.execute("INSERT INTO Salle (id_salle) VALUES (%s)", (id_emplacement,))
            elif nom_type == "machine":
                cursor.execute("INSERT INTO Machine (id_machine) VALUES (%s)", (id_emplacement,))
            else:
                raise Exception(f"Type non reconnu : {nom_type}")

            conn.commit()
            return {
                "status": "success",
                "message": f"{nom_type.capitalize()} ajoutée avec succès",
                "id": id_emplacement
            }

        except Exception as e:
            conn.rollback()
            return {"status": "error", "message": str(e)}
        finally:
            cursor.close()

    def modifier_salle(self, id, nouveau_nom):
        conn = self.mysqlLoc.connection
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE Emplacement
                SET nom_emplacement = %s
                WHERE id_emplacement = %s
            """, (nouveau_nom, id))
            conn.commit()
            return {"status": "success", "message": "Nom modifié avec succès"}
        except Exception as e:
            conn.rollback()
            return {"status": "error", "message": f"Erreur BDD : {str(e)}"}
        finally:
            cursor.close()

    def supprimer_salle(self, id):
        conn = self.mysqlLoc.connection
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM Machine WHERE id_machine = %s", (id,))
            cursor.execute("DELETE FROM Salle WHERE id_salle = %s", (id,))
            cursor.execute("DELETE FROM Emplacement WHERE id_emplacement = %s", (id,))
            conn.commit()
            return {"status": "success", "message": "Emplacement supprimé avec succès"}
        except Exception as e:
            conn.rollback()
            return {"status": "error", "message": f"Erreur BDD : {str(e)}"}
        finally:
            cursor.close()


    def get_all_emplacements_inclus(self):  # salles + machines
        conn = self.mysqlLoc.connection
        cursor = conn.cursor(DICT_CURSOR)

        cursor.execute("""
            SELECT E.id_emplacement, E.nom_emplacement
            FROM Emplacement E
            JOIN TypeEmplacement T ON E.id_typeEmplacement = T.id_typeEmplacement
            WHERE T.nom_typeemplacement IN ('Salle', 'Machine');
        """)
        results = cursor.fetchall()
        cursor.close()
        return results

