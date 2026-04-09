from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS
import time
import random
from datetime import datetime, timezone

# 1) Paramètres de connexion à InfluxDB
INFLUX_URL = "http://localhost:8086"     
INFLUX_TOKEN = "PkPSDezm_YnK2EglW2Y2u8KfApmdXOepSpgJg1iVGlt9MINELAXRnjryvVQ-VETaFiS47j7Mg8QNTQat1r2lzw=="           # clé d'accès
INFLUX_ORG = "sepsis-org"                
INFLUX_BUCKET = "patients"              

# 2) Création du client (connexion)
client = InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG)

# 3) Objet d'écriture (SYNCHRONOUS = écrit tout de suite)
write_api = client.write_api(write_options=SYNCHRONOUS)

patient_id = "001"

print("Envoi en continu... Ctrl+C pour arrêter")

while True:
    # 4) simule des constantes vitales (valeurs plausibles)
    hr = random.randint(80, 140)                # Heart Rate
    map_ = random.randint(55, 95)               # Mean Arterial Pressure
    temp = round(random.uniform(36.8, 39.8), 2) # Température

    # 5) Horodatage explicite (UTC) -> utile pour être cohérent
    now = datetime.now(timezone.utc)

    # 6) Construction d’un point InfluxDB
    point = (
        Point("patient_vitals")
        .tag("patient_id", patient_id)
        .field("HR", hr)
        .field("MAP", map_)
        .field("Temp", temp)
        .time(now)  # on fixe le timestamp
    )

    # 7) Écriture dans le bucket
    write_api.write(bucket=INFLUX_BUCKET, record=point)

    print(f"[{now.isoformat()}] HR={hr} MAP={map_} Temp={temp}")

    # 8) Pause (1 point toutes les 10 secondes pour s'accorder avec compute risk)
    time.sleep(10)

    #axe d'amémioration: la focntionde risque est vraiment pas optimale ( il faudrait fair avec un sorte d'encodage ? là elle ne calcule que les risques enre 0/3,1
    