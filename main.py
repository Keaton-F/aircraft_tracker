from src.api import AeroplanesAPI


def main():
    print("Инициализация API...")
    api = AeroplanesAPI()

    country = "Spain"
    print(f"Запрашиваем координаты и самолеты для страны: {country}...")

    # Получаем список самолетов
    planes = api.get_aeroplanes(country)

    if planes is None:
        print(
            "Не удалось получить данные. Проверьте интернет или статус-код:",
            api.last_status_code,
        )
    elif not planes:
        print(f"В данный момент над страной {country} нет самолетов в системе.")
    else:
        print(f"Успех! Всего найдено самолетов в воздушном пространстве: {len(planes)}")
        print("\nВот данные первых двух самолетов для примера:")
        for plane in planes[:2]:
            print(plane)


if __name__ == "__main__":
    main()
