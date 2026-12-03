from sqlalchemy import create_engine, text

engine = create_engine('postgresql+pg8000://rzd_user:rzd_password@localhost:5433/rzd_intercity_db')

with engine.connect() as conn:
    result = conn.execute(text("SELECT COUNT(*) FROM train_flights;"))
    count = result.fetchone()[0]
    print(f"Всего строк в базе: {count}")
    
    print("\nТоп-3 маршрута (по среднему числу пассажиров):")
    result = conn.execute(text("""
        SELECT route_from, route_to, AVG(passengers) as avg_pass
        FROM train_flights
        GROUP BY route_from, route_to
        ORDER BY avg_pass DESC
        LIMIT 3;
    """))
    for row in result:
        print(f"{row[0]} -> {row[1]}: {int(row[2])} чел. в среднем")
