import sqlite3
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib

# ==========================================
# Connect to SQLite Database
# ==========================================

conn = sqlite3.connect("data/ecommerce.db")

# ==========================================
# Load Tables
# ==========================================

customers = pd.read_sql("SELECT * FROM customers", conn)
orders = pd.read_sql("SELECT * FROM orders", conn)
reviews = pd.read_sql("SELECT * FROM reviews", conn)

conn.close()

# ==========================================
# Feature Engineering
# ==========================================

# Total Orders
total_orders = (
    orders.groupby("customer_id")
    .size()
    .reset_index(name="total_orders")
)

# Total Money Spent
total_spent = (
    orders.groupby("customer_id")["total_amount"]
    .sum()
    .reset_index(name="total_spent")
)

# Average Order Value
avg_order_value = (
    orders.groupby("customer_id")["total_amount"]
    .mean()
    .reset_index(name="avg_order_value")
)

# Average Rating
avg_rating = (
    reviews.groupby("customer_id")["rating"]
    .mean()
    .reset_index(name="avg_rating")
)

# Merge everything
ml_data = customers.merge(total_orders, on="customer_id", how="left")
ml_data = ml_data.merge(total_spent, on="customer_id", how="left")
ml_data = ml_data.merge(avg_order_value, on="customer_id", how="left")
ml_data = ml_data.merge(avg_rating, on="customer_id", how="left")

# Replace missing values
ml_data.fillna(0, inplace=True)
# Save ML dataset
ml_data.to_csv(
    "machine_learning/customer_churn_dataset.csv",
    index=False
)

print("✅ ML dataset saved!")
print("ML Dataset")
print(ml_data.head())

# ==========================================
# Machine Learning
# ==========================================

features = [
    "total_orders",
    "total_spent",
    "avg_order_value",
    "avg_rating"
]

X = ml_data[features]
y = ml_data["churned"]

# Train/Test Split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)

# Random Forest Model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)

# Predictions
y_pred = model.predict(X_test)
predictions = X_test.copy()
predictions["Actual"] = y_test.values
predictions["Predicted"] = y_pred

predictions.to_csv(
    "machine_learning/predictions.csv",
    index=False
)

print("✅ Predictions saved!")

# Evaluation
print("\n==============================")
print("Customer Churn Prediction")
print("==============================")

print(f"\nAccuracy : {accuracy_score(y_test, y_pred):.4f}")

print("\nClassification Report")
report = classification_report(y_test, y_pred)

print(report)

with open(
    "machine_learning/classification_report.txt",
    "w"
) as f:
    f.write(report)

print("✅ Classification report saved!")

# Save Model
joblib.dump(model, "machine_learning/customer_churn_model.pkl")

print("\n✅ Model saved successfully!")
import matplotlib.pyplot as plt

importance = pd.DataFrame({
    "Feature": features,
    "Importance": model.feature_importances_
})

importance = importance.sort_values(
    by="Importance",
    ascending=False
)

print("\nFeature Importance")
print(importance)

plt.figure(figsize=(7,4))
plt.barh(
    importance["Feature"],
    importance["Importance"]
)
plt.xlabel("Importance")
plt.title("Customer Churn Feature Importance")
plt.gca().invert_yaxis()

plt.tight_layout()

plt.savefig("images/feature_importance.png")

plt.show()

print("\n✅ Feature Importance chart saved!")