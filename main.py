from src.api import AeroplanesAPI
from src.aeroplane import Aeroplane
from src.saver import JSONSaver


def main():
    print("Инициализация коннекторов...")
    api = AeroplanesAPI()
    json_saver = JSONSaver()

    # Очищаем файл перед тестом с помощью нашей заглушки
    json_saver.clear_all_data()

    country = "Spain"
    raw_planes = api.get_aeroplanes(country)

    if raw_planes:
        planes_objects = Aeroplane.cast_to_object_list(raw_planes)

        if len(planes_objects) >= 3:
            print(f"\nДобавляем 3 самолета в JSON-файл...")
            for i in range(3):
                json_saver.add_aeroplane(planes_objects[i])

            # Проверяем получение по критериям
            search_country = planes_objects[0].origin_country
            print(f"\n--- Тестируем поиск по критерию (Страна: {search_country}) ---")
            found_planes = json_saver.get_aeroplanes_by_country(search_country)
            print(f"Найдено в файле по запросу '{search_country}': {len(found_planes)} шт.")
            for plane in found_planes:
                print(plane)

    else:
        print("Данные с сервера не получены.")


if __name__ == "__main__":
    main()
