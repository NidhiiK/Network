import pandas as pd
import numpy as np
from tensorflow.keras.models import load_model
from sklearn.preprocessing import MinMaxScaler

# Load the data
rsrp_df = pd.read_csv('rsrp.csv')
rsrq_df = pd.read_csv('rsrq.csv')
sinr_df = pd.read_csv('sinr.csv')

# Merge data on 'Timestamp' and drop rows with missing values
combined_df = pd.merge(pd.merge(rsrp_df, rsrq_df, on='Timestamp'), sinr_df, on='Timestamp')
combined_df.columns = ['Timestamp', 'RSRP', 'RSRQ', 'SINR']
combined_df.dropna(inplace=True)

# Load the saved model
model = load_model('prediction.h5')

# Scale the data
scaler = MinMaxScaler(feature_range=(0, 1))
scaled_data = scaler.fit_transform(combined_df[['RSRP', 'RSRQ', 'SINR']])

# Prepare sequences for prediction
sequence_length = 10
input_sequences = []
for i in range(len(scaled_data) - sequence_length):
    input_sequences.append(scaled_data[i:i + sequence_length])

input_sequences = np.array(input_sequences)

# Make predictions
predicted_scaled = model.predict(input_sequences)
predicted_values = scaler.inverse_transform(predicted_scaled)

# Display predicted values
print("Predicted values (RSRP, RSRQ, SINR):", predicted_values)
