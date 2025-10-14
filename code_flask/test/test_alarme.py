import unittest
from unittest.mock import MagicMock, patch
from modele.alarme import Alarme


class TestAlarme(unittest.TestCase):
    def setUp(self):
        self.mock_mysql = MagicMock()
        self.mock_conn = MagicMock()
        self.mock_cursor = MagicMock()

        self.mock_mysql.connection = self.mock_conn
        self.mock_conn.cursor.return_value = self.mock_cursor

        self.alarme = Alarme(self.mock_mysql)

    def test_get_all_alarmes(self):
        fake_data = [
            {"id_alarme": 1, "identifiant_alarme": "shellyplus1-a1", "nom_emplacement": "Salle 1"},
            {"id_alarme": 2, "identifiant_alarme": "autre", "nom_emplacement": "Salle 2"}
        ]
        self.mock_cursor.fetchall.return_value = fake_data

        result = self.alarme.get_all_alarmes()

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["etat"], "on")
        self.assertEqual(result[1]["etat"], "off")

    def test_ajouter_alarme_success(self):
        result = self.alarme.ajouter_alarme("A1", 1)

        self.mock_cursor.execute.assert_called_once()
        self.mock_conn.commit.assert_called_once()
        self.assertEqual(result["status"], "success")

    def test_ajouter_alarme_fail(self):
        self.mock_cursor.execute.side_effect = Exception("Erreur ajout")
        result = self.alarme.ajouter_alarme("A1", 1)

        self.mock_conn.rollback.assert_called_once()
        self.assertEqual(result["status"], "error")
        self.assertIn("Erreur ajout", result["message"])

    def test_modifier_alarme_success(self):
        result = self.alarme.modifier_alarme(5, "NewName")

        self.mock_cursor.execute.assert_called_once()
        self.mock_conn.commit.assert_called_once()
        self.assertEqual(result["status"], "success")

    def test_modifier_alarme_exception(self):
        self.mock_cursor.execute.side_effect = Exception("Erreur modif")
        with self.assertRaises(Exception) as context:
            self.alarme.modifier_alarme(5, "X")

        self.mock_conn.rollback.assert_called_once()
        self.assertIn("Erreur modif", str(context.exception))

    def test_supprimer_alarme_success(self):
        result = self.alarme.supprimer_alarme(7)

        self.mock_cursor.execute.assert_called_once()
        self.mock_conn.commit.assert_called_once()
        self.assertEqual(result["status"], "success")

    def test_supprimer_alarme_exception(self):
        self.mock_cursor.execute.side_effect = Exception("Suppression KO")
        with self.assertRaises(Exception) as context:
            self.alarme.supprimer_alarme(7)

        self.mock_conn.rollback.assert_called_once()
        self.assertIn("Suppression KO", str(context.exception))

    @patch("modele.mqtt.MQTTClient")
    def test_declencher_alarme_succes(self, mock_mqtt_class):
        self.mock_cursor.fetchone.return_value = {"identifiant_alarme": "shellyplus1-a1"}

        mock_instance = MagicMock()
        mock_mqtt_class.return_value = mock_instance

        success, message = self.alarme.declencher_alarme(1, "on")

        self.assertTrue(success)
        self.assertIn("Commande envoyée", message)
        mock_instance.connect.assert_called_once()
        mock_instance.publish.assert_called_once_with("shellyplus1-a1/command/switch:0", "on")
        mock_instance.disconnect.assert_called_once()



    @patch("modele.alarme.MQTTClient")
    def test_declencher_alarme_erreur_identifiant(self, mock_mqtt_cls):
        self.mock_cursor.fetchone.return_value = {"identifiant_alarme": None}

        success, message = self.alarme.declencher_alarme(1, "on")

        self.assertFalse(success)
        self.assertIn("Identifiant MQTT invalide", message)

    @patch("modele.alarme.MQTTClient")
    def test_declencher_alarme_commande_invalide(self, mock_mqtt_cls):
        self.mock_cursor.fetchone.return_value = {"identifiant_alarme": "abc"}

        success, message = self.alarme.declencher_alarme(1, "INVALID")

        self.assertFalse(success)
        self.assertIn("Commande MQTT invalide", message)


if __name__ == "__main__":
    unittest.main()
