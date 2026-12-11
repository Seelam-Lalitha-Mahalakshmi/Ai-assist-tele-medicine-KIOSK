import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

# -----------------------------
# Load Dataset
# -----------------------------
df = pd.read_csv("dataset/human_vital_signs_dataset_2024.csv")

# -----------------------------
# Drop unnecessary columns
# -----------------------------
df = df.drop(columns=["Patient ID", "Timestamp"])

# -----------------------------
# Encode Gender
# -----------------------------
gender_encoder = LabelEncoder()
df["Gender"] = gender_encoder.fit_transform(df["Gender"])

# -----------------------------
# Encode Target
# -----------------------------
risk_encoder = LabelEncoder()
df["Risk Category"] = risk_encoder.fit_transform(df["Risk Category"])

# -----------------------------
# Features and Target
# -----------------------------
X = df.drop("Risk Category", axis=1)
y = df["Risk Category"]

# -----------------------------
# Train Test Split
# -----------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)

# -----------------------------
# Train Model
# -----------------------------
model = RandomForestClassifier(
    n_estimators=200,
    random_state=42
)

model.fit(X_train, y_train)

# -----------------------------
# Predictions
# -----------------------------
pred = model.predict(X_test)

print("Accuracy:", accuracy_score(y_test, pred))
print(classification_report(y_test, pred))

# -----------------------------
# Save Model
# -----------------------------
joblib.dump(model, "model/model.pkl")
joblib.dump(gender_encoder, "model/gender_encoder.pkl")
joblib.dump(risk_encoder, "model/risk_encoder.pkl")

print("Model Saved Successfully!")