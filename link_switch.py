import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

# Load the data
df = pd.read_csv('network_logs_lte_monitoring.csv')

# Function to calculate LQI
def calculate_lqi(rsrp, rsrq):
    if rsrp >= -80 and rsrq >= -10:
        return 1  # Excellent
    elif -80 > rsrp >= -90 and -10 > rsrq >= -15:
        return 0.75  # Good
    elif -90 > rsrp >= -100 and -15 > rsrq >= -20:
        return 0.5  # Weak
    else:
        return 0.25  # Very low

# Apply LQI calculation
df['LQI'] = df.apply(lambda row: calculate_lqi(row['RSRP (dBm)'], row['RSRQ (dBm)']), axis=1)

# Simulate some PRL values including values greater than 1 for testing
df['PRL'] = np.random.uniform(0, 2, size=len(df))  # Simulating PRL values

# Truth table-based switch logic function (for visualization)
def apply_switch_logic(lqi, prl):
    # Here, we only switch if LQI is less than or equal to 0.25 (poor quality) and PRL is greater than 1
    if lqi <= 0.25 and prl > 1:
        return 1  # Switch
    else:
        return 0  # No switch

# Apply the switch logic manually for comparison
df['Manual_Switch'] = df.apply(lambda row: apply_switch_logic(row['LQI'], row['PRL']), axis=1)

# Data preparation for training and testing
X, y = [], []
window_size = 10  # 'n' samples in the window
threshold = 0.25  # LQI threshold for switching

# Create sliding window features and labels for switching
for i in range(len(df) - window_size):
    X.append(df[['RSRP (dBm)', 'RSRQ (dBm)', 'SINR (dBm)', 'PRL']].iloc[i:i + window_size].values.flatten())
    # Switch if LQI <= 0.25 and PRL > 1
    y.append(1 if df['LQI'].iloc[i + window_size] <= threshold and df['PRL'].iloc[i + window_size] > 1 else 0)

X = np.array(X)
y = np.array(y)

# Split into train and test sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train the model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Make predictions on the test data
predictions = model.predict(X_test)

# Output the classification report for testing data
report = classification_report(y_test, predictions)
print(report)

# Apply the model to the entire dataset for comparison
df['Switch'] = 0  # Reset switch column

# Apply the predictions to the correct data portion (test data)
for i in range(len(predictions)):
    df.loc[len(X_train):len(X_train) + len(predictions) - 1, 'Switch'] = predictions
  # Set switch flag for the test data portion

# Save the results with clear training and testing separation
output_path = 'link_switching_predictions1.csv'
df[['Timestamp', 'RSRP (dBm)', 'RSRQ (dBm)', 'SINR (dBm)', 'LQI', 'PRL', 'Manual_Switch', 'Switch']].to_csv(output_path, index=False)

print(f"Results saved to {output_path}")

# Optional: Show LQI distribution and switch results
print(df['LQI'].describe())
print("LQI Value Counts:\n", df['LQI'].value_counts())
print("Switch Predictions Based on LQI and PRL Thresholds:")
print(df['Switch'].value_counts())
