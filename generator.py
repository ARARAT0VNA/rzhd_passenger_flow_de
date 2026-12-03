import pandas as pd
import numpy as np
import holidays

def generate_intercity_dataset():
    print("1. Подготовка 20 маршрутов (Города-миллионники)...")
    
    # 20 популярных маршрутов. 
    # trains_per_day - сколько рейсов в сутки (влияет на разбивку пассажиров)
    routes = [
        {'from': 'Москва', 'to': 'Санкт-Петербург', 'km': 650, 'base_flow': 15000, 'type': 'high_speed', 'trains': 10},
        {'from': 'Санкт-Петербург', 'to': 'Москва', 'km': 650, 'base_flow': 14000, 'type': 'high_speed', 'trains': 10},
        {'from': 'Москва', 'to': 'Казань', 'km': 800, 'base_flow': 4000, 'type': 'long_distance', 'trains': 4},
        {'from': 'Москва', 'to': 'Нижний Новгород', 'km': 400, 'base_flow': 5000, 'type': 'high_speed', 'trains': 6},
        {'from': 'Москва', 'to': 'Екатеринбург', 'km': 1660, 'base_flow': 3000, 'type': 'long_distance', 'trains': 3},
        {'from': 'Москва', 'to': 'Новосибирск', 'km': 3300, 'base_flow': 1500, 'type': 'long_distance', 'trains': 2},
        {'from': 'Москва', 'to': 'Ростов-на-Дону', 'km': 1200, 'base_flow': 3200, 'type': 'long_distance', 'trains': 4},
        {'from': 'Москва', 'to': 'Краснодар', 'km': 1400, 'base_flow': 3500, 'type': 'long_distance', 'trains': 4},
        {'from': 'Москва', 'to': 'Адлер', 'km': 1800, 'base_flow': 4500, 'type': 'long_distance', 'trains': 5},
        {'from': 'Москва', 'to': 'Симферополь', 'km': 1800, 'base_flow': 3000, 'type': 'long_distance', 'trains': 3},
        {'from': 'Москва', 'to': 'Мурманск', 'km': 1900, 'base_flow': 1200, 'type': 'long_distance', 'trains': 2},
        {'from': 'Москва', 'to': 'Архангельск', 'km': 1100, 'base_flow': 1400, 'type': 'long_distance', 'trains': 2},
        {'from': 'Москва', 'to': 'Калининград', 'km': 1200, 'base_flow': 1000, 'type': 'long_distance', 'trains': 1},
        {'from': 'Москва', 'to': 'Самара', 'km': 1000, 'base_flow': 2500, 'type': 'long_distance', 'trains': 3},
        {'from': 'Москва', 'to': 'Уфа', 'km': 1500, 'base_flow': 2200, 'type': 'long_distance', 'trains': 2},
        {'from': 'Санкт-Петербург', 'to': 'Казань', 'km': 1500, 'base_flow': 900, 'type': 'long_distance', 'trains': 1},
        {'from': 'Екатеринбург', 'to': 'Тюмень', 'km': 300, 'base_flow': 1800, 'type': 'long_distance', 'trains': 4},
        {'from': 'Новосибирск', 'to': 'Омск', 'km': 650, 'base_flow': 2000, 'type': 'long_distance', 'trains': 4},
        {'from': 'Казань', 'to': 'Екатеринбург', 'km': 900, 'base_flow': 1000, 'type': 'long_distance', 'trains': 2},
        {'from': 'Новосибирск', 'to': 'Владивосток', 'km': 5500, 'base_flow': 600, 'type': 'long_distance', 'trains': 1},
    ]
    
    dates = pd.date_range(start='2020-01-01', end='2025-12-31', freq='D')
    all_flights = []
    
    print("2. Генерация ежедневных рейсов (с разбивкой по поездам)...")
    for route in routes:
        # Базовый DataFrame по дням
        df = pd.DataFrame({'date': dates})
        df['route_from'] = route['from']
        df['route_to'] = route['to']
        df['distance_km'] = route['km']
        df['train_type'] = route['type']
        df['year'] = df['date'].dt.year
        df['month'] = df['date'].dt.month
        df['day_of_week'] = df['date'].dt.dayofweek
        
        # --- КОЭФФИЦИЕНТЫ СПРОСА ---
        month_mult = {1: 1.1, 2: 0.9, 3: 0.9, 4: 0.95, 5: 1.1, 6: 1.3, 
                      7: 1.5, 8: 1.5, 9: 1.1, 10: 0.95, 11: 0.9, 12: 1.15}
        dow_mult = {0: 0.9, 1: 0.85, 2: 0.9, 3: 1.0, 4: 1.3, 5: 1.1, 6: 1.3}
        year_mult = {2020: 0.6, 2021: 0.85, 2022: 0.9, 2023: 1.05, 2024: 1.15, 2025: 1.2}
        
        df['daily_total'] = route['base_flow']
        df['daily_total'] *= df['month'].map(month_mult)
        df['daily_total'] *= df['day_of_week'].map(dow_mult)
        df['daily_total'] *= df['year'].map(year_mult)
        
        # Ковидный локдаун
        is_covid = (df['year'] == 2020) & (df['month'].isin([4, 5]))
        df.loc[is_covid, 'daily_total'] *= 0.1
        
        # --- РАЗБИВКА ПО КОНКРЕТНЫМ ПОЕЗДАМ (EXPLODE) ---
        # Каждый маршрут имеет N поездов в день. 
        # Мы создаем отдельные строки для каждого поезда.
        flights = []
        for idx, row in df.iterrows():
            num_trains = route['trains']
            
            # Распределяем пассажиров по поездам (с небольшим перекосом: утренние/вечерние популярнее)
            weights = np.random.uniform(0.8, 1.2, num_trains) 
            weights /= weights.sum()
            passengers_per_train = (row['daily_total'] * weights).astype(int)
            
            # Генерируем время отправления (условно, каждый поезд едет в свой час)
            # Для high_speed поезда ходят каждые 2 часа с 6 утра до 23.
            # Для long_distance - по 1-2 поезда в определенные часы.
            if route['type'] == 'high_speed':
                start_hour = 6
                hours_step = 2
            else:
                start_hour = np.random.randint(0, 12)
                hours_step = 24 // num_trains if num_trains > 0 else 24
                
            for i in range(num_trains):
                departure_hour = (start_hour + i * hours_step) % 24
                
                # Добавляем шум в минуты отправления
                departure_minute = np.random.choice([0, 15, 30, 45])
                
                flight_time = row['date'] + pd.Timedelta(hours=departure_hour, minutes=departure_minute)
                
                # Шум пассажиропотока на конкретный рейс
                noise = np.random.normal(1.0, 0.1)
                actual_passengers = max(0, int(passengers_per_train[i] * noise))
                
                flights.append({
                    'timestamp': flight_time,
                    'route_from': row['route_from'],
                    'route_to': row['route_to'],
                    'distance_km': row['distance_km'],
                    'train_type': row['train_type'],
                    'passengers': actual_passengers
                })
        
        route_df = pd.DataFrame(flights)
        all_flights.append(route_df)
        
    result = pd.concat(all_flights, ignore_index=True)
    
    print("3. Добавление календарных признаков и погоды...")
    result['year'] = result['timestamp'].dt.year
    result['month'] = result['timestamp'].dt.month
    result['day_of_week'] = result['timestamp'].dt.dayofweek
    result['hour'] = result['timestamp'].dt.hour
    
    # Погода для точки отправления (упрощенно для всех - Москва)
    base_temp = {1: -8, 2: -7, 3: -1, 4: 7, 5: 15, 6: 19, 7: 21, 8: 19, 9: 13, 10: 6, 11: -1, 12: -6}
    result['temp_celsius'] = result['month'].map(base_temp) + np.random.normal(0, 4, len(result))
    result['precipitation_mm'] = np.where(np.random.random(len(result)) < 0.3, 
                                          np.random.exponential(2.0, len(result)), 0.0)
    
    result['temp_celsius'] = result['temp_celsius'].round(1)
    result['precipitation_mm'] = result['precipitation_mm'].round(1)
    
    # Праздники
    ru_holidays = holidays.RU(years=result['year'].unique().tolist())
    result['is_holiday'] = result['timestamp'].dt.date.apply(lambda x: x in ru_holidays)
    
    print("4. Инъекция аномалий (выбросы, пропуски, дубликаты)...")
    # Выбросы
    mask_outlier = np.random.random(len(result)) < 0.01
    result.loc[mask_outlier, 'passengers'] = 999999
    
    # Пропуски в температуре
    mask_nan = np.random.random(len(result)) < 0.02
    result.loc[mask_nan, 'temp_celsius'] = np.nan
    
    # Дубликаты (сбой ETL)
    duplicates = result.sample(frac=0.01, random_state=42)
    result = pd.concat([result, duplicates], ignore_index=True)
    
    result = result.sort_values(by=['timestamp', 'route_from', 'route_to']).reset_index(drop=True)
    
    result.to_csv('raw_intercity.csv', index=False)
    print(f"\nУспех! Сгенерировано {len(result)} строк.")
    print("Файл сохранен как raw_intercity.csv")
    print(result.head())

if __name__ == "__main__":
    generate_intercity_dataset()