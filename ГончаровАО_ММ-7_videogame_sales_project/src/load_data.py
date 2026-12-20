import csv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = PROJECT_ROOT / "data" / "vgsales.csv"

def load_games(path=CSV_PATH):
    rows = []
    with open(path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                year = int(float(row["Year"]))
                global_sales = float(row["Global_Sales"])
                na_sales = float(row["NA_Sales"])
                eu_sales = float(row["EU_Sales"])
                jp_sales = float(row["JP_Sales"])
                other_sales = float(row["Other_Sales"])
                if not row.get("Genre") or not row.get("Platform"):
                    continue
                rows.append({
                    "name": row["Name"],
                    "platform": row["Platform"],
                    "year": year,
                    "genre": row["Genre"],
                    "publisher": row.get("Publisher", ""),
                    "na_sales": na_sales,
                    "eu_sales": eu_sales,
                    "jp_sales": jp_sales,
                    "other_sales": other_sales,
                    "global_sales": global_sales,
                })
            except (ValueError, TypeError, KeyError):
                continue
    return rows

if __name__ == "__main__":
    games = load_games()
    print(f"Загружено корректных записей: {len(games)}")