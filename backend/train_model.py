import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import joblib
import os

import os
import pandas as pd

print("Current Working Directory:", os.getcwd())  

df = pd.read_csv("dataset/student_performance_cleaned.csv")
# Load dataset
df = pd.read_csv("dataset/student_performance_cleaned.csv")

# Convert gender to numeric
df["gender"] = df["gender"].map({"Male": 0, "Female": 1})

# Features & Target
X = df.drop(["result"], axis=1)
y = df["result"]

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train model
model = RandomForestClassifier()
model.fit(X_train, y_train)

# Create model folder if not exists
if not os.path.exists("model"):
    os.makedirs("model")

# Save model
joblib.dump(model, "model/model.pkl")

print("Model trained and saved successfully!")