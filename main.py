from src.api import AeroplanesAPI
from src.aeroplane import Aeroplane
from src.saver import JSONSaver
from src.utils import filter_aeroplanes, sort_aeroplanes_by_altitude_desc, get_top_aeroplanes


def user_interaction() -> None:
    """Функция для интерактивного взаимодействия с пользователем через консоль. Украшена~"""
    print("=" * 60)
    print("ДОБРО ПОЖАЛОВАТЬ В СИСТЕМУ МОНИТОРИНГА САМОЛЕТОВ (AIRCRAFT TRACKER)")
    print("=" * 60)

    # Инициализируем коннекторы и API
    api = AeroplanesAPI()
    json_saver = JSONSaver()

    while True:
        country_scan = input(
            "\nВведите название страны для сканирования воздушного пространства (или 'exit' для выхода): ").strip()
        if country_scan.lower() == 'exit':
            print("Программа завершена. Удачного полета!")
            break

        print(f"[Процесс] Запрашиваем данные для: {country_scan}...")
        raw_data = api.get_aeroplanes(country_scan)

        if raw_data is None:
            print(f"[Ошибка] Не удалось получить данные. Статус-код сервера: {api.last_status_code}")
            continue

        # Преобразуем сырые списки в объекты нашего класса (срабатывает валидация)
        all_planes = Aeroplane.cast_to_object_list(raw_data)
        print(f"[Успех] Всего обнаружено самолетов в воздухе: {len(all_planes)}")

        if not all_planes:
            print("В этой локации сейчас пусто. Попробуйте другую страну.")
            continue

        # Взаимодействие: Топ N по высоте
        try:
            top_n_input = input("Сколько самолетов вывести в ТОП по высоте полета? (Например: 5): ").strip()
            top_n = int(top_n_input) if top_n_input else 5
        except ValueError:
            print("[Внимание] Некорректный ввод числа. По умолчанию выводим ТОП-5.")
            top_n = 5

        # Взаимодействие: Фильтрация по стране регистрации
        filter_input = input(
            "Введите страны регистрации для фильтрации через пробел (или нажмите Enter для пропуска): ").strip()
        filter_countries = filter_input.split() if filter_input else []

        # Фильтруем
        filtered_planes = filter_aeroplanes(all_planes, filter_countries)

        # Сортируем по убыванию высоты (DESC)
        sorted_planes = sort_aeroplanes_by_altitude_desc(filtered_planes)

        # Обрезаем до ТОП N
        final_top = get_top_aeroplanes(sorted_planes, top_n)

        print(f"\n--- РЕЗУЛЬТАТ: ТОП-{len(final_top)} САМОЛЕТОВ (Сортировка по высоте DESC) ---")
        if not final_top:
            print("Нет самолетов, соответствующих заданным критериям.")
        else:
            # Очищаем старые результаты перед записью новой выборки пользователя
            json_saver.clear_all_data()

            for index, plane in enumerate(final_top, start=1):
                print(f"{index}. {plane}")
                # Автоматическое сохранение каждого объекта в JSON-файл
                json_saver.add_aeroplane(plane)

            print(f"\n[Инфо] Эти {len(final_top)} самолетов успешно зафиксированы в 'data/aeroplanes.json'")

        print("=" * 60)


if __name__ == "__main__":
    user_interaction()
