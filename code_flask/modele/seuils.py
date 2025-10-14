try:
    import MySQLdb.cursors
    DICT_CURSOR = MySQLdb.cursors.DictCursor
except ImportError:
    MySQLdb = None
    DICT_CURSOR = None

class Seuil:
    def __init__(self, mysql):
        self.mysql = mysql

    def get_all_seuils(self):
        conn = self.mysql.connection
        cursor = conn.cursor(DICT_CURSOR)
        cursor.execute("""
            SELECT s.id_seuil, s.correct_seuil, s.limite_seuil, t.nom_typemesure
            FROM Seuil s
            JOIN TypeMesure t ON s.id_typemesure = t.id_typemesure
        """)
        resultats = cursor.fetchall()
        cursor.close()
        return resultats

    def modifier_seuils(self, id_seuil, correct_seuil, limite_seuil):
        conn = self.mysql.connection
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE Seuil 
                SET correct_seuil = %s, limite_seuil = %s
                WHERE id_seuil = %s
            """, (correct_seuil, limite_seuil, id_seuil))
            conn.commit()
            return {"status": "success", "message": "Seuils modifiés"}
        except Exception as e:
            conn.rollback()
            return {"status": "error", "message": str(e)}
        finally:
            cursor.close()
