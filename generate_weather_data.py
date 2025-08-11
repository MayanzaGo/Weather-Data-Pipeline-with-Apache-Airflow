import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

# Output path 
output_path = './airflow/include/weather.csv'
os.makedirs(os.path.dirname(output_path), exist_ok=True)

# Date range for 2024
start_date = datetime(2024, 1, 1)
end_date = datetime(2024, 12, 31)
dates = pd.date_range(start=start_date, end=end_date)

# Generate data
np.random.seed(42)

temperature = np.random.normal(loc=20, scale=5, size=len(dates))  # Avg temp around 20°C
humidity = np.random.randint(30, 90, size=len(dates))  # 30–90%
wind_speed = np.random.uniform(0, 40, size=len(dates))  # km/h
precipitation = np.random.uniform(0, 20, size=len(dates))  # mm

df = pd.DataFrame({
    'date': dates.strftime('%Y-%m-%d'),
    'temperature': np.round(temperature, 1),
    'humidity': humidity,
    'wind_speed': np.round(wind_speed, 1),
    'precipitation': np.round(precipitation, 1)
})

# Randomly introduce NaNs (10% missing values in each column except date)
for col in ['temperature', 'humidity', 'wind_speed', 'precipitation']:
    df.loc[df.sample(frac=0.1, random_state=random.randint(0, 100)).index, col] = np.nan

# Save to CSV
df.to_csv(output_path, index=False)
print(f"Weather data generated: {output_path}")
print(df.head(10))
