import os
from abc import ABC, abstractmethod

import requests
from dotenv import load_dotenv
from opensky_api import OpenSkyApi  # type: ignore # Игнорируем отсутствие тайпингов в библиотеке


class BaseAPI(ABC):
    """Абстрактный класс для работы с API сервисов."""

    @abstractmethod
    def get_country_coordinates(self, country_name: str) -> list[str] | None:
        """Получает географические координаты (boundingbox) страны."""
        pass

    @abstractmethod
    def get_aeroplanes(self, country_name: str) -> list[list] | None:
        """Получает информацию о самолетах в воздушном пространстве страны."""
        pass


class AeroplanesAPI(BaseAPI):
    """Класс для работы с API OpenStreetMap (Nominatim) и официальным клиентом OpenSky."""

    def __init__(self) -> None:
        self.nominatim_url: str = "https://openstreetmap.org"
        self.opensky_client: OpenSkyApi = OpenSkyApi()
        self.aeroplanes: list[list] = []
        self.last_status_code: int | None = None

        load_dotenv()
        self._email: str = os.getenv("USER_EMAIL", "educational_project@example.com")

    def get_country_coordinates(self, country_name: str) -> list[str] | None:
        """Получает координаты boundingbox для указанной страны из Nominatim."""
        params = {"q": country_name, "format": "json", "limit": 1}
        headers = {"User-Agent": f"SkyproAircraftTrackerProject/1.0 (Contact: {self._email})"}

        try:
            response = requests.get(self.nominatim_url, params=params, headers=headers, timeout=10)
            self.last_status_code = response.status_code

            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) > 0:
                    return data[0].get("boundingbox")
            return None
        except requests.RequestException:
            return None

    def get_aeroplanes(self, country_name: str) -> list[list] | None:
        """Получает самолеты через официальный opensky-api без ошибок 403."""
        boundingbox = self.get_country_coordinates(country_name)
        if not boundingbox:
            return None

        try:
            # Превращаем в явный словарь строк/чисел, чтобы обрадовать mypy
            bbox = (
                float(boundingbox[0]),
                float(boundingbox[1]),
                float(boundingbox[2]),
                float(boundingbox[3]),
            )

            response = self.opensky_client.get_states(bbox=bbox)
            self.last_status_code = 200 if response is not None else 400

            if response and response.states:
                raw_states_list = []
                for s in response.states:
                    raw_states_list.append(
                        [
                            s.icao24,
                            s.callsign,
                            s.origin_country,
                            s.time_position,
                            s.last_contact,
                            s.longitude,
                            s.latitude,
                            s.baro_altitude,
                            s.on_ground,
                            s.velocity,
                            s.true_track,
                            s.vertical_rate,
                            s.sensors,
                            s.geo_altitude,
                            s.squawk,
                            s.spi,
                            s.position_source,
                            s.category,
                        ]
                    )
                self.aeroplanes = raw_states_list
                return self.aeroplanes

            self.aeroplanes = []
            return self.aeroplanes

        except Exception:
            self.last_status_code = 500
            return None
