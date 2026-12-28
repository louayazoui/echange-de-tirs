import io
import zipfile
import requests

BASE = "https://raw.githubusercontent.com/prathamSharma25/Lionel-Messi-Career-Analysis-EDA-ML/HEAD/Data"

r = requests.get(f"{BASE}/events.zip", timeout=120)
r.raise_for_status()
with zipfile.ZipFile(io.BytesIO(r.content)) as z:
    nom = next(n for n in z.namelist() if n.endswith("events.csv") and "__MACOSX" not in n)
    with open("events.csv", "wb") as f:
        f.write(z.read(nom))

r = requests.get(f"{BASE}/ginf.csv", timeout=60)
r.raise_for_status()
with open("ginf.csv", "wb") as f:
    f.write(r.content)

print("OK")
