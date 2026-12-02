import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

CSV_FILENAME = 'variant_19.csv'


def generate_data():
    """Частина 1: Генерація даних та збереження у CSV"""
    np.random.seed(42)
    n_days = 180
    dates = pd.date_range(start='2026-01-01', periods=n_days, freq='D')
    districts = np.random.choice(['Center', 'North', 'South'], size=n_days)

    aqi_pm25 = np.round(np.random.gamma(shape=3.5, scale=15.0, size=n_days) + 5.0, 2)
    aqi_o3 = np.clip(np.round(np.random.normal(loc=45.0, scale=12.0, size=n_days), 2), 5.0, None)

    df = pd.DataFrame({
        'date': dates,
        'district': districts,
        'aqi_pm25': aqi_pm25,
        'aqi_o3': aqi_o3
    })
    df.to_csv(CSV_FILENAME, index=False)
    print(f"\n[OK] Дані за 180 днів успішно згенеровано та збережено у '{CSV_FILENAME}'.")


def load_data():
    """Допоміжна функція для перевірки та завантаження CSV"""
    if not os.path.exists(CSV_FILENAME):
        print(f"\n[Помилка] Файл '{CSV_FILENAME}' не знайдено! Спочатку оберіть пункт 1 (Генерація даних).")
        return None
    df = pd.read_csv(CSV_FILENAME)
    df['date'] = pd.to_datetime(df['date'])
    return df


def analyze_means(df):
    """Частина 2.1: Середні значення по районах"""
    mean_by_district = df.groupby('district')[['aqi_pm25', 'aqi_o3']].mean().round(2)
    print("\n--- Середні показники AQI по районах ---")
    print(mean_by_district)


def analyze_worst_days(df):
    """Частина 2.2: Топ-5 днів з найгіршою якістю повітря"""
    worst_5 = df.nlargest(5, 'aqi_pm25')[['date', 'district', 'aqi_pm25', 'aqi_o3']]
    print("\n--- Топ-5 днів з найвищим рівнем PM2.5 ---")
    print(worst_5.to_string(index=False))


def analyze_rolling_center(df):
    """Частина 2.3: 7-денне ковзне середнє для району 'Center'"""
    df_center = df[df['district'] == 'Center'].sort_values('date').copy()
    df_center['pm25_rolling_7d'] = df_center['aqi_pm25'].rolling(window=7).mean().round(2)
    print("\n--- 7-денне ковзне середнє PM2.5 для району 'Center' (перші 15 записів) ---")
    print(df_center[['date', 'aqi_pm25', 'pm25_rolling_7d']].head(15).to_string(index=False))


def analyze_pollution_episodes(df):
    """Частина 2.4 (Додатково*): Епізоди забруднення (> 90-й перцентиль)"""
    p90_threshold = df['aqi_pm25'].quantile(0.9)
    episodes = (
        df[df['aqi_pm25'] > p90_threshold]
        .groupby('district')
        .size()
        .reindex(['Center', 'North', 'South'], fill_value=0)
    )
    print(f"\n--- Епізоди забруднення (поріг 90-го перцентиля: {p90_threshold:.2f}) ---")
    print(episodes)


def plot_results(df):
    """Частина 3: Побудова та збереження графіків"""
    df_center = df[df['district'] == 'Center'].sort_values('date').copy()
    df_center['pm25_rolling_7d'] = df_center['aqi_pm25'].rolling(window=7).mean()

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Графік 1: Лінійний графік для 'Center'
    axes[0].plot(
        df_center['date'], df_center['aqi_pm25'],
        label='Вихідні дані (PM2.5)', color='steelblue', alpha=0.5, marker='o', markersize=4
    )
    axes[0].plot(
        df_center['date'], df_center['pm25_rolling_7d'],
        label='7-денне ковзне середнє', color='crimson', linewidth=2.2
    )
    axes[0].set_title("Динаміка AQI PM2.5 у районі 'Center'", fontsize=12, fontweight='bold')
    axes[0].set_xlabel('Дата', fontsize=10)
    axes[0].set_ylabel('Індекс AQI (PM2.5)', fontsize=10)
    axes[0].legend()
    axes[0].grid(True, linestyle='--', alpha=0.6)
    axes[0].tick_params(axis='x', rotation=45)

    # Графік 2: Boxplot aqi_o3 по районах
    districts_order = ['Center', 'North', 'South']
    o3_data = [df[df['district'] == d]['aqi_o3'] for d in districts_order]

    box = axes[1].boxplot(o3_data, tick_labels=districts_order, patch_artist=True)
    for patch, color in zip(box['boxes'], ['#8ecae6', '#90be6d', '#f4a261']):
        patch.set_facecolor(color)

    axes[1].set_title('Розподіл концентрації Озону (AQI O3) за районами', fontsize=12, fontweight='bold')
    axes[1].set_xlabel('Район (District)', fontsize=10)
    axes[1].set_ylabel('Індекс AQI (O3)', fontsize=10)
    axes[1].grid(True, axis='y', linestyle='--', alpha=0.6)

    plt.tight_layout()
    plt.savefig('variant_19_plots.png', dpi=150)
    print("\n[OK] Графіки побудовано та збережено у 'variant_19_plots.png'.")
    plt.show()


def main_menu():
    while True:
        print("\n" + "=" * 48)
        print("   ЛАБОРАТОРНА РОБОТА №6 | ВАРІАНТ 19 (AQI)")
        print("=" * 48)
        print("1. [Частина 1] Згенерувати дані та зберегти у CSV")
        print("2. [Частина 2] Середні AQI (PM2.5 та O3) по районах")
        print("3. [Частина 2] Топ-5 днів з найгіршою якістю повітря")
        print("4. [Частина 2] 7-денне ковзне середнє для 'Center'")
        print("5. [Додатково*] Епізоди забруднення (> 90-й перцентиль)")
        print("6. [Частина 3] Побудувати графіки (Matplotlib)")
        print("7. Виконати всі етапи послідовно")
        print("0. Вихід")
        print("=" * 48)

        choice = input("Оберіть пункт меню (0-7): ").strip()

        if choice == '1':
            generate_data()
        elif choice == '2':
            df = load_data()
            if df is not None:
                analyze_means(df)
        elif choice == '3':
            df = load_data()
            if df is not None:
                analyze_worst_days(df)
        elif choice == '4':
            df = load_data()
            if df is not None:
                analyze_rolling_center(df)
        elif choice == '5':
            df = load_data()
            if df is not None:
                analyze_pollution_episodes(df)
        elif choice == '6':
            df = load_data()
            if df is not None:
                plot_results(df)
        elif choice == '7':
            generate_data()
            df = load_data()
            if df is not None:
                analyze_means(df)
                analyze_worst_days(df)
                analyze_rolling_center(df)
                analyze_pollution_episodes(df)
                plot_results(df)
        elif choice == '0':
            print("Роботу завершено.")
            break
        else:
            print("\n[Помилка] Невірний вибір. Введіть цифру від 0 до 7.")


if __name__ == '__main__':
    main_menu()
