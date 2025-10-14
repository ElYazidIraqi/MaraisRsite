import unittest
from unittest.mock import MagicMock
from modele.seuils import Seuil


class TestSeuil(unittest.TestCase):
    def setUp(self):
        self.mock_mysql = MagicMock()
        self.mock_conn = MagicMock()
        self.mock_cursor = MagicMock()

        self.mock_mysql.connection = self.mock_conn
        self.mock_conn.cursor.return_value = self.mock_cursor

        self.seuil_model = Seuil(self.mock_mysql)

    def test_get_all_seuils(self):
        fake_data = [
            {"id_seuil": 1, "limite_seuil": 50, "nom_typemesure": "TVOC"},
            {"id_seuil": 2, "limite_seuil": 80, "nom_typemesure": "PM2.5"}
        ]
        self.mock_cursor.fetchall.return_value = fake_data

        result = self.seuil_model.get_all_seuils()

        self.mock_cursor.execute.assert_called_once()
        self.assertEqual(result, fake_data)

    def test_modifier_seuils_succes(self):
        result = self.seuil_model.modifier_seuils(1, 20, 42)

        self.mock_cursor.execute.assert_called_once()
        self.mock_conn.commit.assert_called_once()
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["message"], "Seuils modifiés")

    def test_modifier_seuils_erreur(self):
        self.mock_cursor.execute.side_effect = Exception("Problème BDD")

        result = self.seuil_model.modifier_seuils(1, 10, 99)

        self.mock_conn.rollback.assert_called_once()
        self.assertEqual(result["status"], "error")
        self.assertIn("Problème BDD", result["message"])


if __name__ == "__main__":
    unittest.main()
