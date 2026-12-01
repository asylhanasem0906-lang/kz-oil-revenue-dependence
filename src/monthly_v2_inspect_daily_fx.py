from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

path = ROOT / "data/raw/Официальные (рыночные) курсы валют (1).xlsx"

df = pd.read_excel(
    path,
    sheet_name="Sheet1",
    header=None
)

print("Shape:", df.shape)

print("\n=== FIRST 8 ROWS ===")
print(df.head(8).to_string(index=False, header=False))

print("\n=== LAST 5 ROWS ===")
print(df.tail(5).to_string(index=False, header=False))