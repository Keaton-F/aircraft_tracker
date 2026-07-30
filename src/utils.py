from src.aeroplane import Aeroplane


def filter_aeroplanes(aeroplanes: list[Aeroplane], countries: list[str]) -> list[Aeroplane]:
    """Фильтрует список самолетов по странам регистрации (без учета регистра)."""
    if not countries:
        return aeroplanes

    # Переводим искомые страны в нижний регистр для надежности сравнения
    countries_lower = [c.lower() for c in countries]
    return [
        p for p in aeroplanes
        if p.origin_country.lower() in countries_lower
    ]


def sort_aeroplanes_by_altitude_desc(aeroplanes: list[Aeroplane]) -> list[Aeroplane]:
    """Сортирует самолеты по высоте полета по убыванию (DESC)."""
    # Используем lambda, так как магические методы класса по умолчанию сравнивают по скорости
    return sorted(aeroplanes, key=lambda x: x.baro_altitude, reverse=True)


def get_top_aeroplanes(aeroplanes: list[Aeroplane], n: int) -> list[Aeroplane]:
    """Возвращает первые N самолетов из списка."""
    if n <= 0:
        return []
    return aeroplanes[:n]
