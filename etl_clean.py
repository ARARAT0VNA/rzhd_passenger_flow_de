import pandas as pd
import numpy as np

def clean_intercity_data():
    print("1. Загрузка сырых данных...")
    df = pd.read_csv('raw_intercity.csv')
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    initial_len = len(df)
    
    print("2. Удаление дубликатов...")
    # Один и тот же поезд не может уйти дважды в одну минуту
    df = df.drop_duplicates(subset=['timestamp', 'route_from', 'route_to'], keep='first')
    print(f"   Удалено дубликатов: {initial_len - len(df)}")
    
    print("3. Обработка выбросов (аномалий)...")
    # Выбросы 999999 превращаем в NaN
    df.loc[df['passengers'] >= 999999, 'passengers'] = np.nan
    df.loc[df['passengers'] < 0, 'passengers'] = np.nan
    
    # Считаем медиану для каждого маршрута, чтобы заполнить выбросы
    median_passengers = df.groupby(['route_from', 'route_to'])['passengers'].transform('median')
    df['passengers'] = df['passengers'].fillna(median_passengers)
    df['passengers'] = df['passengers'].astype(int) # Возвращаем целые числа
    
    print("4. Заполнение пропусков в погоде...")
    # Заполняем предыдущим значением (forward fill)
    df['temp_celsius'] = df['temp_celsius'].ffill()
    df['precipitation_mm'] = df['precipitation_mm'].fillna(0.0)
    
    print("5. Добавление новых признаков (Feature Engineering)...")
    # Извлекаем полезные признаки из времени
    df['hour'] = df['timestamp'].dt.hour
    df['day_of_week'] = df['timestamp'].dt.dayofweek
    df['is_weekend'] = df['day_of_week'].isin([5, 6])
    df['month'] = df['timestamp'].dt.month
    df['year'] = df['timestamp'].dt.year
    
    df = df.sort_values(by=['timestamp']).reset_index(drop=True)
    
    df.to_csv('clean_intercity.csv', index=False)
    print(f"\nУспех! Очищено {len(df)} строк. Сохранено в clean_intercity.csv")

if __name__ == "__main__":
    clean_intercity_data()