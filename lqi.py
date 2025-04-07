import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense
from tensorflow.keras.models import load_model

# Load the data
df = pd.read_csv('network_logs_lte_monitoring.csv')

# Preprocess: Calculate LQI based on RSRP and RSRQ values
def calculate_lqi(rsrp, rsrq):
    if rsrp >= -80 and rsrq >= -10:
        return 1  # Excellent
    elif -80 > rsrp >= -90 and -10 > rsrq >= -15:
        return 0.75  # Good
    elif -90 > rsrp >= -100 and -15 > rsrq >= -20:
        return 0.5  # Weak
    else:
        return 0.25  # Very low

df['LQI'] = df.apply(lambda row: calculate_lqi(row['RSRP (dBm)'], row['RSRQ (dBm)']), axis=1)

# Prepare the data for training (using sliding windows)
X, y = [], []
window_size = 10  # 'n' samples in the window
threshold = 0.25  # LT - Loss threshold for switching

for i in range(len(df) - window_size):
    X.append(df[['RSRP (dBm)', 'RSRQ (dBm)', 'SINR (dBm)']].iloc[i:i+window_size].values)
    y.append(1 if df['LQI'].iloc[i+window_size] < threshold else 0)  # 1 for switch, 0 for no switch

X = np.array(X)
y = np.array(y)

# Build the model
model = Sequential()
model.add(LSTM(64, input_shape=(window_size, 3)))  # LSTM for time series
model.add(Dense(1, activation='sigmoid'))  # Binary classification

model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

# Train the model
model.fit(X, y, epochs=10, batch_size=32)

# Convert the model to TensorFlow Lite
converter = tf.lite.TFLiteConverter.from_keras_model(model)
tflite_model = converter.convert()

# Save the TFLite model
with open('/mnt/data/link_switching_model.tflite', 'wb') as f:
    f.write(tflite_model)

# Make predictions and store timestamps when switching is required
df['Switch'] = 0  # Initially no switching

predictions = model.predict(X)
switch_timestamps = []

# Store results if the model predicts a switch
for i, pred in enumerate(predictions):
    if pred > 0.5:  # Switch if probability > 0.5
        df['Switch'].iloc[i + window_size] = 1
        switch_timestamps.append(df['Timestamp'].iloc[i + window_size])

# Save results to CSV
output_path = 'link_switching_predictions.csv'
df[['Timestamp', 'RSRP (dBm)', 'RSRQ (dBm)', 'SINR (dBm)', 'LQI', 'Switch']].to_csv(output_path, index=False)

output_path  # Provide the link for downloading
