import pandas as pd
import numpy as np

n_rows = 20_000_000

floats = []
for i in range(n_rows):
    decimals = np.random.randint(0, 7)  # number of decimals between 0 and 6
    num = round(np.random.random() * 1e6, decimals)  # random float up to 1,000,000
    floats.append(num)

df = pd.DataFrame({"random_number": floats})

file_path = "random_floats_20M.csv"
df.to_csv(file_path, index=False)