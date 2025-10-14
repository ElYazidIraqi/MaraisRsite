import unittest
from unittest.mock import MagicMock
from modele.sonde import Sonde


class TestSonde(unittest.TestCase):
    def setUp(self):
        self.mock_mysql = MagicMock()
        self.mock_conn = MagicMock()
        self.mock_cursor = MagicMock()

        self.mock_mysql.connection = self.mock_conn
        self.mock_conn.cursor.return_value = self.mock_cursor

        self.sonde = Sonde(self.mock_mysql)

    # ---------- AJOUTER ----------
    def test_ajouter_sonde_success(self):
        result = self.sonde.ajouter_sonde("Sonde_X1", 1)

        self.mock_cursor.execute.assert_called_once()
        self.mock_conn.commit.assert_called_once()
        self.assertEqual(result["status"], "success")

    def test_ajouter_sonde_fail(self):
        self.mock_cursor.execute.side_effect = Exception("Erreur ajout")

        result = self.sonde.ajouter_sonde("FailSonde", 99)

        self.mock_conn.rollback.assert_called_once()
        self.assertEqual(result["status"], "error")
        self.assertIn("Erreur ajout", result["message"])

    # ---------- MODIFIER ----------
    def test_modifier_sonde_success(self):
        result = self.sonde.modifier_sonde(5, "Sonde_Modif")

        self.mock_cursor.execute.assert_called_once()
        self.mock_conn.commit.assert_called_once()
        self.assertEqual(result["status"], "success")

    def test_modifier_sonde_exception(self):
        self.mock_cursor.execute.side_effect = Exception("Erreur modif")
        with self.assertRaises(Exception) as context:
            self.sonde.modifier_sonde(5, "BadName")

        self.mock_conn.rollback.assert_called_once()
        self.assertIn("Erreur modif", str(context.exception))

    # ---------- SUPPRIMER ----------
    def test_supprimer_sonde_success(self):
        result = self.sonde.supprimer_sonde(3)

        self.mock_cursor.execute.assert_called_once()
        self.mock_conn.commit.assert_called_once()
        self.assertEqual(result["status"], "success")

    def test_supprimer_sonde_exception(self):
        self.mock_cursor.execute.side_effect = Exception("Erreur suppression")
        with self.assertRaises(Exception) as context:
            self.sonde.supprimer_sonde(3)

        self.mock_conn.rollback.assert_called_once()
        self.assertIn("Erreur suppression", str(context.exception))


if __name__ == '__main__':
    unittest.main()
