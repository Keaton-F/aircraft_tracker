import json
import os
from abc import ABC, abstractmethod
from src.aeroplane import Aeroplane


class BaseSaver(ABC):
    """Абстрактный класс для сохранения и управления данными о самолетах."""

    @abstractmethod
    def add_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Добавляет самолет в хранилище."""
        pass

    @abstractmethod
    def get_aeroplanes_by_country(self, country_name: str) -> list[dict]:
        """Получает данные из хранилища по указанной стране регистрации."""
        pass

    @abstractmethod
    def delete_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Удаляет информацию о конкретном самолете из хранилища."""
        pass

    @abstractmethod
    def clear_all_data(self) -> None:
        """Заглушка для будущей интеграции с БД: полная очистка хранилища."""
        pass


class JSONSaver(BaseSaver):
    """Класс-коннектор для сохранения информации о самолетах в JSON-файл."""

    def __init__(self, filename: str = "aeroplanes.json") -> None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.data_dir = os.path.join(base_dir, "data")
        self.file_path = os.path.join(self.data_dir, filename)

        # создаем папку data, если её нет
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

        # если файл не существует, создаем его с пустым JSON-списком внутри
        if not os.path.exists(self.file_path):
            self._save_to_file([])

    def _read_file(self) -> list[dict]:
        """Приватный вспомогательный метод для безопасного чтения данных из файла."""
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _save_to_file(self, data: list[dict]) -> None:
        """Приватный вспомогательный метод для записи данных в файл."""
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def add_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Добавляет самолет в JSON-файл, исключая дубликаты по позывному."""
        if not isinstance(aeroplane, Aeroplane):
            return

        data = self._read_file()

        # превращаем объект в словарь перед записью в JSON
        plane_dict = {
            "callsign": aeroplane.callsign,
            "origin_country": aeroplane.origin_country,
            "velocity": aeroplane.velocity,
            "baro_altitude": aeroplane.baro_altitude,
        }

        # проверяем, нет ли уже самолета с таким же позывным в файле
        for item in data:
            if item.get("callsign") == aeroplane.callsign:
                return  # если дубликат найден, выходим

        data.append(plane_dict)
        self._save_to_file(data)

    def get_aeroplanes_by_country(self, country_name: str) -> list[dict]:
        """Получает из JSON-файла список самолетов, отфильтрованных по стране регистрации."""
        data = self._read_file()
        if not country_name:
            return data

        # ищем совпадения без учета регистра
        filtered_data = [
            item for item in data
            if item.get("origin_country", "").lower() == country_name.lower()
        ]
        return filtered_data

    def delete_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Удаляет информацию о самолете из JSON-файла по его позывному."""
        if not isinstance(aeroplane, Aeroplane):
            return

        data = self._read_file()
        # сохраняем все элементы, кроме удаляемого самолета
        updated_data = [item for item in data if item.get("callsign") != aeroplane.callsign]

        self._save_to_file(updated_data)

    def clear_all_data(self) -> None:
        """
        Реализация заглушки: метод обязателен по интерфейсу BaseSaver,
        но для JSON-файла просто перезаписывает его пустым списком.
        """
        self._save_to_file([])
