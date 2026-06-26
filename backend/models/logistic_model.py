import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder

# -----------------------------
# LOAD DATASET
# -----------------------------
df = pd.read_csv("backend/dataset/ciciot2023_sample.csv")

# -----------------------------
# ENCODE DEVICE TYPE
# -----------------------------
device_encoder = LabelEncoder()
df["device_type"] = device_encoder.fit_transform(df["device_type"])

# -----------------------------
# ENCODE ATTACK LABELS
# -----------------------------
label_encoder = LabelEncoder()
df["label_encoded"] = label_encoder.fit_transform(df["label"])

# -----------------------------
# FEATURES
# -----------------------------
X = df[
    [
        "device_type",
        "flow_duration",
        "packet_rate",
        "byte_rate",
        "src_port",
        "dst_port",
        "protocol",
        "syn_flag_count",
        "ack_flag_count",
        "fin_flag_count",
        "rst_flag_count",
    ]
]

y = df["label_encoded"]

# -----------------------------
# TRAIN MODEL
# -----------------------------
model = LogisticRegression(max_iter=1000)
model.fit(X, y)

# -----------------------------
# PREDICTION FUNCTION
# -----------------------------
def predict_attack(
    device_type,
    flow_duration,
    packet_rate,
    byte_rate,
    src_port,
    dst_port,
    protocol,
    syn_flag_count,
    ack_flag_count,
    fin_flag_count,
    rst_flag_count,
):

    device_type = device_encoder.transform([device_type])[0]

    sample = [[
        device_type,
        flow_duration,
        packet_rate,
        byte_rate,
        src_port,
        dst_port,
        protocol,
        syn_flag_count,
        ack_flag_count,
        fin_flag_count,
        rst_flag_count,
    ]]

    pred = model.predict(sample)[0]

    attack_name = label_encoder.inverse_transform([pred])[0]

    confidence = model.predict_proba(sample).max()

    return {
        "attack": attack_name,
        "confidence": float(confidence)
    }