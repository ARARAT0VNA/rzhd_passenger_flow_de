import pandas as pd
import numpy as np

def audit_dataset(file_path='raw_intercity.csv'):
    print(f"=== АУДИТ ДАТАСЕТА: {file_path} ===\n")
    
    # 1. Загрузка
    df = pd.read_csv(file_path)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # 2. Размер и колонки
    print(f"1. РАЗМЕР: {len(df)} строк, {len(df.columns)} колонок.")
    print(f"   Колонки: {df.columns.tolist()}\n")
    
    # 3. Проверка типов данных
    print("2. ТИПЫ ДАННЫХ:")
    print(df.dtypes.to_string(), "\n")
    
    # 4. Поиск пропусков (NaN)
    print("3. ПРОПУСКИ (NaN):")
    missing = df.isnull().sum()
    missing = missing[missing > 0]
    if len(missing) > 0:
        print(missing.to_string())
    else:
        print("   Пропусков нет.")
    print("\n")
    
    # 5. Проверка аномалий (выбросы 999999)
    print("4. АНОМАЛИИ (Выбросы турникетов):")
    outliers = df[df['passengers'] >= 999999]
    print(f"   Найдено выбросов (999999): {len(outliers)}")
    
    # Отрицательные значения
    negatives = df[df['passengers'] < 0]
    print(f"   Отрицательных значений: {len(negatives)}\n")
    
    # 6. Проверка дубликатов
    print("5. ДУБЛИКАТЫ:")
    # Дубликат = одинаковое время, маршрут, поезд
    dup_count = df.duplicated(subset=['timestamp', 'route_from', 'route_to']).sum()
    print(f"   Найдено полных дубликатов рейсов: {dup_count}\n")
    
    # 7. Проверка маршрутов
    print("6. МАРШРУТЫ:")
    print(f"   Уникальных направлений (откуда-куда): {len(df.groupby(['route_from', 'route_to']))}")
    
    # Выведем топ-5 самых загруженных маршрутов (по среднему потоку)
    # Исключаем выбросы 999999 для честной статистики
    clean_for_stats = df[df['passengers'] < 999999]
    top_routes = clean_for_stats.groupby(['route_from', 'route_to'])['passengers'].mean().sort_values(ascending=False).head(5)
    print("\n   Топ-5 маршрутов по среднему пассажиропотоку за рейс:")
    for (f, t), val in top_routes.items():
        print(f"   - {f} -> {t}: {int(val)} чел.")
    print("\n")
    
    # 8. Проверка времени (часы отправления)
    print("7. РАСПРЕДЕЛЕНИЕ ПО ЧАСАМ ОТПРАВЛЕНИЯ:")
    hourly_counts = clean_for_stats['timestamp'].dt.hour.value_counts().sort_index()
    print("   (Количество поездов, отправляющихся в этот час)")
    for hour, count in hourly_counts.items():
        bar = "#" * int(count / (hourly_counts.max() / 20)) # Визуальная шкала
        print(f"   {hour:02d}:00 - {count:5d} рейсов {bar}")
    
    print("\n=== АУДИТ ЗАВЕРШЕН ===")

if __name__ == "__main__":
    audit_dataset()