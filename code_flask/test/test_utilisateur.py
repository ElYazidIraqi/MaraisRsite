import unittest
from unittest.mock import MagicMock
from modele.sonde import Sonde


class TestSondeMinimal(unittest.TestCase):
    def setUp(self):
        self.mock_mysql = MagicMock()
        self.mock_conn = MagicMock()
        self.mock_cursor = MagicMock()

        self.mock_mysql.connection = self.mock_conn
        self.mock_conn.cursor.return_value = self.mock_cursor

        self.sonde = Sonde(self.mock_mysql)

    def test_ajouter_sonde_succes(self):
        result = self.sonde.ajouter_sonde("SondeTest", 7)

        self.mock_cursor.execute.assert_called_once()
        self.mock_conn.commit.assert_called_once()
        self.assertEqual(result["status"], "success")
        self.assertIn("ajoutée", result["message"])

    def test_ajouter_sonde_echec(self):
        self.mock_cursor.execute.side_effect = Exception("Erreur simulée")

        result = self.sonde.ajouter_sonde("SondeFail", 99)

        self.mock_conn.rollback.assert_called_once()
        self.assertEqual(result["status"], "error")
        self.assertIn("Erreur simulée", result["message"])


if __name__ == '__main__':
    unittest.main()
