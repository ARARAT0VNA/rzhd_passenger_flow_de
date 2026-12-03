import pandas as pd
from sqlalchemy import create_engine

def load_data():
    # Подключаемся к нашему контейнеру
    # Было: 'postgresql+pg8000://rzd_user:rzd_password@localhost:5432/rzd_intercity_db'
    engine = create_engine('postgresql+pg8000://rzd_user:rzd_password@localhost:5433/rzd_intercity_db')    
    print("Чтение очищенных данных...")
    df = pd.read_csv('clean_intercity.csv')
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    print("Загрузка в PostgreSQL (таблица train_flights)...")
    # Метод to_sql автоматически создаст таблицу и зальет данные
    df.to_sql('train_flights', engine, if_exists='replace', index=False, chunksize=10000)
    
    print("Успех! Данные успешно загружены в базу!")

if __name__ == "__main__":
    load_data()