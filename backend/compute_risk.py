import time
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS


# 1) Paramètres InfluxDB
INFLUX_URL = "http://localhost:8086"   # InfluxDB tourne sur ton ordinateur
INFLUX_TOKEN = "PkPSDezm_YnK2EglW2Y2u8KfApmdXOepSpgJg1iVGlt9MINELAXRnjryvVQ-VETaFiS47j7Mg8QNTQat1r2lzw=="         # clé d'accès (comme un mot de passe API)
INFLUX_ORG = "sepsis-org"              # ton organisation
INFLUX_BUCKET = "patients"             # ton bucket
PATIENT_ID = "001"                     # le patient qu'on analyse


# 2) Connexion InfluxDB
client = InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG)
query_api = client.query_api()
write_api = client.write_api(write_options=SYNCHRONOUS)


# 3) Fonction: lire la dernière valeur d’un champ
def get_last_value(field_name: str):
    """
    Lit la DERNIÈRE valeur (last) du champ demandé (HR/MAP/Temp) pour PATIENT_ID
    dans la measurement patient_vitals.
    """
    flux = f'''
from(bucket: "{INFLUX_BUCKET}")
  |> range(start: -30m)
  |> filter(fn: (r) => r._measurement == "patient_vitals")
  |> filter(fn: (r) => r.patient_id == "{PATIENT_ID}")
  |> filter(fn: (r) => r._field == "{field_name}")
  |> last()
'''
    tables = query_api.query(flux, org=INFLUX_ORG)

    for table in tables:
        for record in table.records:
            return record.get_value()

    return None


# 4) Fonction: calculer un score de risque simple

def compute_risk(hr, map_, temp):
    """
    Score interprétable entre 0 et 1.
    On compte combien de "signaux dangereux" sont présents.
    """
    alerts = 0

    if hr is not None and hr > 120:      # tachycardie
        alerts += 1
    if map_ is not None and map_ < 65:   # hypotension
        alerts += 1
    if temp is not None and temp > 38.5: # fièvre
        alerts += 1

    risk_score = alerts / 3.0
    return risk_score, alerts


# 5) Boucle: analyser toutes les 10 secondes et écrire le résultat
print("Analyse en continu... Ctrl+C pour arrêter")

while True:
    hr = get_last_value("HR")
    map_ = get_last_value("MAP")
    temp = get_last_value("Temp")

    risk_score, alerts = compute_risk(hr, map_, temp)

    # Écrire le score dans InfluxDB pour l’afficher dans Grafana
    point = (
        Point("patient_risk")
        .tag("patient_id", PATIENT_ID)
        .field("risk_score", float(risk_score))
        .field("alerts_count", int(alerts))
    )

    write_api.write(bucket=INFLUX_BUCKET, org=INFLUX_ORG, record=point)

    print(f"HR={hr} MAP={map_} Temp={temp} -> risk={risk_score:.2f} alerts={alerts}/3")

    time.sleep(10)