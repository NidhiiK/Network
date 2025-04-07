import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# Function to calculate LQI based on RSRP and RSRQ
def calculate_lqi(rsrp, rsrq):
    if rsrq is not None and rsrq >= 0.25:
        return rsrq
    return rsrp

# Function to decide whether to switch based on LQI and PRL
def decide_switch(lte1_lqi, lte1_prl, lte2_lqi, lte2_prl, prl_threshold=0.5):
    if (lte1_lqi <= 0.25 or lte1_prl < prl_threshold) and (lte2_lqi > 0.25 and lte2_prl >= prl_threshold):
        return 1  # Switch to LTE2
    elif (lte2_lqi <= 0.25 or lte2_prl < prl_threshold) and (lte1_lqi > 0.25 and lte1_prl >= prl_threshold):
        return 0  # Stay on LTE1
    elif (lte1_lqi <= 0.25 and lte2_lqi <= 0.25) or (lte1_prl < prl_threshold and lte2_prl < prl_threshold):
        return -1  # Both links are bad, show link down
    return 0  # Stay on the same link

# Generate random data for LTE1 and LTE2
def generate_data(num_samples):
    data = []
    start_time = datetime.now()
    for i in range(num_samples):
        timestamp = start_time + timedelta(seconds=i)

        # Random values for LTE1 and LTE2 parameters
        lte1_rsrp = round(random.uniform(0.1, 1.0), 2)
        lte1_rsrq = round(random.uniform(0.1, 1.0), 2)
        lte1_sinr = round(random.uniform(0.1, 1.0), 2)
        lte1_prl = round(random.uniform(0.1, 1.0), 2)
        lte1_lqi = calculate_lqi(lte1_rsrp, lte1_rsrq)

        lte2_rsrp = round(random.uniform(0.1, 1.0), 2)
        lte2_rsrq = round(random.uniform(0.1, 1.0), 2)
        lte2_sinr = round(random.uniform(0.1, 1.0), 2)
        lte2_prl = round(random.uniform(0.1, 1.0), 2)
        lte2_lqi = calculate_lqi(lte2_rsrp, lte2_rsrq)

        switch = decide_switch(lte1_lqi, lte1_prl, lte2_lqi, lte2_prl)

        data.append({
            'Timestamp': timestamp,
            'LTE1_RSRP': lte1_rsrp,
            'LTE1_RSRQ': lte1_rsrq,
            'LTE1_SINR': lte1_sinr,
            'LTE1_PRL': lte1_prl,
            'LTE1_LQI': lte1_lqi,
            'LTE2_RSRP': lte2_rsrp,
            'LTE2_RSRQ': lte2_rsrq,
            'LTE2_SINR': lte2_sinr,
            'LTE2_PRL': lte2_prl,
            'LTE2_LQI': lte2_lqi,
            'Switch': switch  # 1: Switch to LTE2, 0: Stay on LTE1, -1: Link Down
        })

    return pd.DataFrame(data)

# Generate the dataset
num_samples = 1000  # You can increase the number of samples as needed
df = generate_data(num_samples)

# Save to CSV
df.to_csv('link_switching_data.csv', index=False)

print("Dataset generated and saved as 'link_switching_data.csv'")
