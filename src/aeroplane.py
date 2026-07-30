class Aeroplane:
    """Класс для работы с информацией о самолете."""

    def __init__(self, callsign: str, origin_country: str, velocity: float, baro_altitude: float) -> None:
        # Валид и очистка позывного
        if not callsign or not isinstance(callsign, str) or not callsign.strip():
            self.callsign: str = "UNKNOWN"
        else:
            self.callsign: str = callsign.strip()

        # Валид страны регистрации
        self.origin_country: str = origin_country if origin_country else "Unknown Country"

        # Валид скорости полета (не может быть отрицательной)
        if velocity is None or velocity < 0:
            self.velocity: float = 0.0
        else:
            self.velocity: float = float(velocity)

        # Валид высоты полета (может быть нулевой, если на земле)
        if baro_altitude is None or baro_altitude < 0:
            self.baro_altitude: float = 0.0
        else:
            self.baro_altitude: float = float(baro_altitude)

    def __repr__(self) -> str:
        """Вывод объекта."""
        return (f"Самолет {self.callsign} ({self.origin_country}) | "
                f"Скорость: {self.velocity} м/с | Высота: {self.baro_altitude} м")

    @classmethod
    def cast_to_object_list(cls, raw_data: list[list]) -> list["Aeroplane"]:
        """Преобразует массив сырых данных от API в список объектов Aeroplane."""
        object_list = []
        if not raw_data:
            return object_list

        for plane in raw_data:
            try:
                callsign = plane[1]          # Callsign - позывной рейса
                origin_country = plane[2]    # Страна регистрации ВС
                baro_altitude = plane[7]     # baro_altitude - барометрическая высота
                velocity = plane[9]          # velocity - горизонтальная скорость

                object_list.append(cls(callsign, origin_country, velocity, baro_altitude))
            except IndexError:
                continue
        return object_list


    def __lt__(self, other: "Aeroplane") -> bool:
        """Сравнение 'меньше' (сначала по скорости, затем по высоте)."""
        if not isinstance(other, Aeroplane):
            return NotImplemented
        # Используем сравнение кортежей: если скорости равны, сравнится высота
        return (self.velocity, self.baro_altitude) < (other.velocity, other.baro_altitude)

    def __gt__(self, other: "Aeroplane") -> bool:
        """Сравнение 'больше' (сначала по скорости, затем по высоте)."""
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return (self.velocity, self.baro_altitude) > (other.velocity, other.baro_altitude)

    def __eq__(self, other: "Aeroplane") -> bool:
        """Сравнение 'равно' (и скорость, и высота одинаковы)."""
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.velocity == other.velocity and self.baro_altitude == other.baro_altitude
