
import pandas as pd
import os
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

# Load dataset
data = pd.read_csv("dataset/soil_data.csv")

# Input and output
X = data[["N", "P", "K", "pH", "temperature", "humidity"]]
y = data["fertility"]

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Train model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)

# Check accuracy
predictions = model.predict(X_test)
print("Model Accuracy:", accuracy_score(y_test, predictions))

# Create models folder
os.makedirs("models", exist_ok=True)

# Save model
joblib.dump(model, "models/soil_model.pkl")

print("soil_model.pkl created successfully!")
