import pandas as pd
import numpy as np

df = pd.DataFrame({'Temp': np.random.uniform(10, 35, 20)})

arr = df['Temp'].to_numpy()

mean_val = np.mean(arr)
std_val = np.std(arr)

mask = (arr < mean_val - 2 * std_val) | (arr > mean_val + 2 * std_val)

print(df[mask])