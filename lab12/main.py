import pandas as pd
from pathlib import Path
from urllib.request import urlretrieve

BASE_DIR = Path(__file__).parent
URL = (
    "https://raw.githubusercontent.com/an-2-an/data/master/"
    "StudentsPerformance.csv"
)
CSV_FILE = BASE_DIR / "StudentsPerformance.csv"
CONCLUSIONS_FILE = BASE_DIR / "conclusions.txt"

def load_data():
    """Скачивает и загружает таблицу с результатами школьников."""
    if not CSV_FILE.exists():
        print("Скачивание CSV...")
        urlretrieve(URL, CSV_FILE)
    df = pd.read_csv(CSV_FILE)
    required_columns = [
        "gender",
        "race/ethnicity",
        "parental level of education",
        "lunch",
        "test preparation course",
        "math score",
        "reading score",
        "writing score"
    ]
    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Отсутствует столбец: {column}")

    return df

def analyze_data(df):
    """Выполняет анализ данных."""
    math_by_education = (
        df.groupby("parental level of education")["math score"]
        .mean()
        .sort_values(ascending=False)
    )
    gender_counts = df["gender"].value_counts()
    math_by_preparation = (
        df.groupby("test preparation course")["math score"]
        .mean()
    )
    reading_by_race = (
        df.groupby("race/ethnicity")["reading score"]
        .mean()
    )
    average_reading = df["reading score"].mean()
    df["Total score"] = (
        df["math score"]
        + df["reading score"]
        + df["writing score"]
    )
    return (
        math_by_education,
        gender_counts,
        math_by_preparation,
        reading_by_race,
        average_reading
    )

def make_conclusions(df, results):
    """Формирует четыре вывода"""
    (
        math_by_education,
        gender_counts,
        math_by_preparation,
        reading_by_race,
        average_reading
    ) = results
    best_education = math_by_education.idxmax()
    best_math_score = math_by_education.max()
    largest_gender = gender_counts.idxmax()
    largest_gender_count = gender_counts.max()
    completed = math_by_preparation["completed"]
    not_completed = math_by_preparation["none"]
    difference = completed - not_completed

    if difference > 0:
        preparation_result = "выше у прошедших подготовку"
    elif difference < 0:
        preparation_result = "выше у не проходивших подготовку"
    else:
        preparation_result = "одинаковы"

    best_race = reading_by_race.idxmax()
    worst_race = reading_by_race.idxmin()
    lines = [
        "ВЫВОДЫ ПО ЛАБОРАТОРНОЙ РАБОТЕ №12",
        "",
        "1. Образование родителей:",
        (
            f"Наибольший средний балл по математике "
            f"у группы «{best_education}» — "
            f"{best_math_score:.2f} балла."
        ),
        "",
        "2. Гендерное распределение:",
        (
            f"Самая многочисленная группа — {largest_gender}. "
            f"Количество студентов: {largest_gender_count}."
        ),
        "",
        "3. Подготовка к тесту:",
        (
            f"Средний балл прошедших подготовку: {completed:.2f}. "
            f"Не проходивших: {not_completed:.2f}. "
            f"Разница: {abs(difference):.2f} балла; "
            f"{preparation_result}."
        ),
        "",
        "4. Результаты по чтению:",
        (
            f"Общий средний балл: {average_reading:.2f}. "
            f"Самый высокий средний результат у группы "
            f"{best_race}: {reading_by_race[best_race]:.2f}. "
            f"Самый низкий — у группы {worst_race}: "
            f"{reading_by_race[worst_race]:.2f}."
        ),
        "",
        "Средние баллы по всем группам race/ethnicity:"
    ]
    for group, score in reading_by_race.items():
        lines.append(f"{group}: {score:.2f}")
    CONCLUSIONS_FILE.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

def main():
    print("Лабораторная работа 12 — Yandex DataLens")
    print("=" * 45)
    df = load_data()
    print(f"Загружено студентов: {len(df)}")
    results = analyze_data(df)
    (
        math_by_education,
        gender_counts,
        math_by_preparation,
        reading_by_race,
        average_reading
    ) = results
    print("\nСредний балл по математике:")
    print(math_by_education.round(2))
    print("\nКоличество студентов по gender:")
    print(gender_counts)
    print("\nСредний балл по подготовке:")
    print(math_by_preparation.round(2))
    print("\nСредний балл по чтению:")
    print(reading_by_race.round(2))
    print(f"\nОбщий средний балл по чтению: {average_reading:.2f}")
    make_conclusions(df, results)
    print("\nФайл conclusions.txt успешно создан!")
    print("Анализ завершён.")

if __name__ == "__main__":
    main()