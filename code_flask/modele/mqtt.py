import paho.mqtt.client as mqtt
import ssl

class MQTTClient:
    def __init__(self, broker, port, username, password):
        self.client = mqtt.Client()
        self.broker = broker
        self.port = port

        self.client.username_pw_set(username, password)
        self.client.tls_set(cert_reqs=ssl.CERT_NONE)
        self.client.tls_insecure_set(True)

    def connect(self):
        try:
            self.client.connect(self.broker, self.port, 60)
            self.client.loop_start()
            print("Connexion MQTT réussie")
        except Exception as e:
            print(f"Erreur connexion MQTT : {e}")
            raise e

    def publish(self, topic, payload):
        self.client.publish(topic, payload)
        print(f"Message publié sur {topic} : {payload}")

    def disconnect(self):
        self.client.loop_stop()
        self.client.disconnect()
        print("Déconnexion MQTT")
