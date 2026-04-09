from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

# 1) Paramètres de connexion 
INFLUX_URL = "http://localhost:8086"
INFLUX_TOKEN = "PkPSDezm_YnK2EglW2Y2u8KfApmdXOepSpgJg1iVGlt9MINELAXRnjryvVQ-VETaFiS47j7Mg8QNTQat1r2lzw=="
INFLUX_ORG = "sepsis-org"
INFLUX_BUCKET = "patients"

# 2) Création du client (connexion à InfluxDB)
client = InfluxDBClient(url=INFLUX_URL,token=INFLUX_TOKEN,org=INFLUX_ORG)

# 3) On prépare l'API d'écriture (write_api)
write_api = client.write_api(write_options=SYNCHRONOUS)

# 4) On crée un "point" (une mesure horodatée)
# measurement = "patient_vitals" (nom de la table logique)
# tag = patient_id (pour filtrer facilement par patient)
# fields = HR, MAP, Temp (les valeurs mesurées)
point = (Point("patient_vitals").tag("patient_id", "001").field("HR", 100).field("MAP", 70).field("Temp", 38.2))

# 5) On écrit le point dans InfluxDB
write_api.write(bucket=INFLUX_BUCKET, record=point)

print(" Point écrit dans InfluxDB : patient_id=001, HR=100, MAP=70, Temp=38.2")