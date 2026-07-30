from src.api import AeroplanesAPI
from src.aeroplane import Aeroplane


def main():
    print("Инициализация API...")
    api = AeroplanesAPI()

    country = "Spain"
    print(f"Запрашиваем данные для страны: {country}...")
    raw_planes = api.get_aeroplanes(country)

    if raw_planes:
        planes_objects = Aeroplane.cast_to_object_list(raw_planes)
        print(f"Успешно создано и провалидировано объектов Aeroplane: {len(planes_objects)}")

        if len(planes_objects) >= 2:
            print("\n--- Проверка вывода ---")
            p1 = planes_objects[0]
            p2 = planes_objects[1]
            print("Самолет 1:", p1)
            print("Самолет 2:", p2)

            print("\n--- Проверка умного сравнения (Скорость + Высота) ---")
            if p1 > p2:
                print(f"Результат: {p1.callsign} имеет приоритет по параметрам, чем {p2.callsign}")
            elif p1 < p2:
                print(f"Результат: {p1.callsign} уступает по параметрам, чем {p2.callsign}")
            else:
                print(f"Результат: Параметры самолетов полностью идентичны")
    else:
        print("Данные не получены.")


if __name__ == "__main__":
    main()
