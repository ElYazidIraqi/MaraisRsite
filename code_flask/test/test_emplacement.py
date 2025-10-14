import unittest
from unittest.mock import MagicMock
from modele.emplacement import Emplacement


class TestEmplacement(unittest.TestCase):
    def setUp(self):
        self.mock_mysql = MagicMock()
        self.mock_conn = MagicMock()
        self.mock_cursor = MagicMock()

        self.mock_mysql.connection = self.mock_conn
        self.mock_conn.cursor.return_value = self.mock_cursor

        self.emplacement = Emplacement(self.mock_mysql)

    def test_get_all_emplacements(self):
        fake_data = [{"id_emplacement": 1, "nom_emplacement": "Salle 1"}]
        self.mock_cursor.fetchall.return_value = fake_data

        result = self.emplacement.get_all_emplacements()

        self.mock_cursor.execute.assert_called_once()
        self.assertEqual(result, fake_data)

    def test_get_all_emplacements_by_type(self):
        self.mock_cursor.fetchall.return_value = [{"id_emplacement": 2, "nom_emplacement": "Machine 1"}]

        result = self.emplacement.get_all_emplacements_by_type("Machine")

        self.mock_cursor.execute.assert_called_once()
        self.assertIsInstance(result, list)

    def test_ajouter_emplacement_et_associer_salle(self):
        self.mock_cursor.fetchone.return_value = ["Salle"]
        self.mock_cursor.lastrowid = 42

        result = self.emplacement.ajouter_emplacement_et_associer("Salle A", 1)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["id"], 42)

    def test_ajouter_emplacement_type_invalide(self):
        self.mock_cursor.fetchone.return_value = ["Invalide"]

        result = self.emplacement.ajouter_emplacement_et_associer("Truc", 9)

        self.assertEqual(result["status"], "error")
        self.assertIn("Type non reconnu", result["message"])

    def test_modifier_salle_success(self):
        result = self.emplacement.modifier_salle(3, "NomTest")

        self.mock_cursor.execute.assert_called_once()
        self.mock_conn.commit.assert_called_once()
        self.assertEqual(result["status"], "success")

    def test_modifier_salle_fail(self):
        self.mock_cursor.execute.side_effect = Exception("Erreur SQL")

        result = self.emplacement.modifier_salle(3, "Erreur")

        self.mock_conn.rollback.assert_called_once()
        self.assertEqual(result["status"], "error")

    def test_supprimer_salle_success(self):
        result = self.emplacement.supprimer_salle(5)

        self.assertEqual(result["status"], "success")
        self.mock_conn.commit.assert_called_once()

    def test_supprimer_salle_fail(self):
        self.mock_cursor.execute.side_effect = Exception("Erreur suppression")

        result = self.emplacement.supprimer_salle(5)

        self.mock_conn.rollback.assert_called_once()
        self.assertEqual(result["status"], "error")

    def test_get_all_emplacements_inclus(self):
        self.mock_cursor.fetchall.return_value = [{"id_emplacement": 8, "nom_emplacement": "Salle ou Machine"}]

        result = self.emplacement.get_all_emplacements_inclus()

        self.assertEqual(type(result), list)
        self.mock_cursor.execute.assert_called_once()


if __name__ == '__main__':
    unittest.main()