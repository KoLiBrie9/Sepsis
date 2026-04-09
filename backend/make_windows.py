import pandas as pd
import numpy as np

#paramètres
CSV_PATH = "Dataset (3).csv"   
WINDOW_T = 6                  # fenêtre passée (6 heures)
HORIZON_H = 6                 # prédire sepsis dans 6 heures


# 1) Charger le CSV
df = pd.read_csv(CSV_PATH)

# si une colonne unnamed  existe, on l'enlève( ici pas de colonnes unamed)
#if "Unnamed: 0" in df.columns:
 #   df = df.drop(columns=["Unnamed: 0"])


# 2) Définir la colonne temps 
time_col = "ICULOS" if "ICULOS" in df.columns else "Hour"

# =========
# 3) Trier les données : très important pour tout ce qu'on va faire
# =========
df = df.sort_values(["Patient_ID", time_col]).reset_index(drop=True)

# =========
# 4) Construire la cible "sepsis dans +6h"
#    y(t) = SepsisLabel(t + 6)
# =========
df["y_future"] = (
    df.groupby("Patient_ID")["SepsisLabel"]
      .shift(-HORIZON_H)
)

# Les dernières heures n'ont pas de futur => y_future = NaN
# On supprime ces lignes car on ne peut pas les utiliser pour l'apprentissage
df = df.dropna(subset=["y_future"]).copy()

# Convertir en int (0/1)
df["y_future"] = df["y_future"].astype(int)

# =========
# 5) Choisir les features (colonnes X)
#    On enlève les identifiants et labels
# =========
exclude = {"Patient_ID", time_col, "SepsisLabel", "y_future"}
feature_cols = [c for c in df.columns if c not in exclude]

print("Nombre de features:", len(feature_cols))
print("Exemples de features:", feature_cols[:10])

# =========
# 6) Construire les fenêtres glissantes (X) et les labels (y)
#    Pour chaque patient, on crée des fenêtres de taille WINDOW_T
# =========
X_list = []
y_list = []
meta_list = []  # pour debug (patient, heure t)

for pid, g in df.groupby("Patient_ID", sort=False):
    g = g.sort_values(time_col).reset_index(drop=True)

    # On prend les features sous forme de matrice [n_heures, n_features]
    Xg = g[feature_cols].to_numpy(dtype=np.float32)
    yg = g["y_future"].to_numpy(dtype=np.int64)
    tg = g[time_col].to_numpy()

    # On crée une fenêtre pour chaque t à partir de WINDOW_T-1
    for t in range(WINDOW_T - 1, len(g)):
        window = Xg[t - WINDOW_T + 1 : t + 1, :]   # shape (T, F)
        label = yg[t]                               # y_future à l'heure t

        X_list.append(window)
        y_list.append(label)
        meta_list.append((pid, tg[t]))

X = np.stack(X_list)              # shape (N, T, F)
y = np.array(y_list, dtype=int)   # shape (N,)

print("\n✅ Dataset fenêtres construit")
print("X shape (N, T, F) =", X.shape)
print("y shape (N,)      =", y.shape)
print("T (fenêtre)       =", WINDOW_T, "heures")
print("H (horizon)       =", HORIZON_H, "heures")

# =========
# 7) Sauvegarder (pour l'étape ML suivante)
# =========
np.savez_compressed("windows_T6_H6.npz", X=X, y=y, feature_cols=np.array(feature_cols), meta=np.array(meta_list, dtype=object))
print("\n✅ Sauvegardé -> windows_T6_H6.npz")