from collections import defaultdict
from pathlib import Path
import sys
import numpy as np
import matplotlib.pyplot as plt
from load_data import load_games

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

RESULTS = PROJECT_ROOT / "results"
CHARTS = PROJECT_ROOT / "charts"

def sum_by_category(rows, field, value_field):
    totals = defaultdict(float)
    for row in rows:
        totals[row[field]] += row[value_field]
    return dict(totals)

def average(values):
    return sum(values) / len(values) if values else 0.0

def year_totals(rows):
    return sum_by_category(rows, "year", "global_sales")

def group_average(rows, platform):
    values = [r["global_sales"] for r in rows if r["platform"] == platform]
    return average(values), len(values)

def calculate(rows):
    genres = sum_by_category(rows, "genre", "global_sales")
    platforms = sum_by_category(rows, "platform", "global_sales")
    years = year_totals(rows)
    global_values = [r["global_sales"] for r in rows]
    na_shares = [
        r["na_sales"] / r["global_sales"] * 100
        for r in rows if r["global_sales"] > 0
    ]
    ps2_avg, ps2_count = group_average(rows, "PS2")
    x360_avg, x360_count = group_average(rows, "X360")
    return {
        "genres": genres, "platforms": platforms, "years": years,
        "global_values": global_values, "na_shares": na_shares,
        "ps2_avg": ps2_avg, "ps2_count": ps2_count,
        "x360_avg": x360_avg, "x360_count": x360_count,
    }

def write_answers(rows, result):
    RESULTS.mkdir(exist_ok=True)
    top_genre = max(result["genres"], key=result["genres"].get)
    top_platform = max(result["platforms"], key=result["platforms"].get)
    peak_year = max(result["years"], key=result["years"].get)
    lines = [
        f"Корректных строк прочитано: {len(rows)}",
        f"Суммарные мировые продажи: {sum(result['global_values']):.2f} млн копий",
        f"Средние мировые продажи одной игры: {average(result['global_values']):.3f} млн копий",
        f"Жанр с наибольшими суммарными продажами: {top_genre} ({result['genres'][top_genre]:.2f} млн)",
        f"Платформа с наибольшими суммарными продажами: {top_platform} ({result['platforms'][top_platform]:.2f} млн)",
        f"Год с наибольшими суммарными продажами: {peak_year} ({result['years'][peak_year]:.2f} млн)",
        f"Средние продажи игры на PS2: {result['ps2_avg']:.3f} млн; игр: {result['ps2_count']}",
        f"Средние продажи игры на X360: {result['x360_avg']:.3f} млн; игр: {result['x360_count']}",
        f"Средняя доля Северной Америки в мировых продажах одной игры: {average(result['na_shares']):.2f}%",
    ]
    (RESULTS / "answers.txt").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))

def make_numpy_block(rows):
    values = np.array([r["global_sales"] for r in rows], dtype=float)
    print("\nNumPy:")
    print("Форма массива продаж:", values.shape)
    print("Среднее:", values.mean())
    print("Максимум:", values.max())
    above_average = values[values > values.mean()]
    print("Количество игр с продажами выше среднего:", len(above_average))
    table = np.array([[r["na_sales"], r["global_sales"]] for r in rows], dtype=float)
    print("Форма таблицы [NA, Global]:", table.shape)
    print("Первые три строки и два столбца:")
    print(table[:3, :2])

def make_charts(rows, result):
    CHARTS.mkdir(exist_ok=True)
    #суммарные продажи по годам.
    years = sorted(result["years"])
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(years, [result["years"][y] for y in years], marker="o")
    ax.set(title="Мировые продажи видеоигр по годам",
           xlabel="Год выпуска", ylabel="Продажи, млн копий")
    fig.savefig(CHARTS / "sales_by_year.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    #продажи по жанрам.
    genres = sorted(result["genres"], key=result["genres"].get, reverse=True)
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(genres, [result["genres"][g] for g in genres])
    ax.set(title="Мировые продажи по жанрам",
           xlabel="Жанр", ylabel="Продажи, млн копий")
    ax.tick_params(axis="x", rotation=35)
    ax.set_ylim(bottom=0)
    fig.savefig(CHARTS / "sales_by_genre.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    #распределение продаж одной игры.
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(result["global_values"], bins=30, edgecolor="black")
    ax.set(title="Распределение мировых продаж одной игры",
           xlabel="Продажи, млн копий", ylabel="Количество игр")
    fig.savefig(CHARTS / "sales_distribution.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    #продажи в Северной Америке и мире.
    na = [r["na_sales"] for r in rows]
    glob = [r["global_sales"] for r in rows]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(na, glob, alpha=0.45)
    ax.set(title="Продажи в Северной Америке и во всём мире",
           xlabel="Северная Америка, млн копий",
           ylabel="Мировые продажи, млн копий")
    fig.savefig(CHARTS / "na_vs_global.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

def main():
    rows = load_games()
    if not rows:
        raise SystemExit("Данные не загружены. Поместите vgsales.csv в папку data/.")
    result = calculate(rows)
    write_answers(rows, result)
    make_numpy_block(rows)
    make_charts(rows, result)
    print("Готово: результаты в results/, графики в charts/.")

if __name__ == "__main__":
    main()