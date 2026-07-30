import os
from unittest.mock import MagicMock, patch

import pytest

from src.aeroplane import Aeroplane
from src.api import AeroplanesAPI
from src.saver import JSONSaver
from src.utils import filter_aeroplanes, get_top_aeroplanes, sort_aeroplanes_by_altitude_desc

# 1. ТЕСТЫ ДЛЯ КЛАССА AEROPLANE (Валидация, Сравнение и Cast)


def test_aeroplane_creation_and_validation():
    """Проверяет корректность создания объекта и очистку данных."""
    plane = Aeroplane("  IBE3142  ", "Spain", 250.5, 10500.0)
    assert plane.callsign == "IBE3142"
    assert plane.origin_country == "Spain"
    assert plane.velocity == 250.5
    assert plane.baro_altitude == 10500.0

    bad_plane = Aeroplane("", None, -100.0, None)
    assert bad_plane.callsign == "UNKNOWN"
    assert bad_plane.origin_country == "Unknown Country"
    assert bad_plane.velocity == 0.0
    assert bad_plane.baro_altitude == 0.0


def test_aeroplane_comparison():
    """Проверяет умное кортежное сравнение самолетов (Скорость + Высота)."""
    plane_slow = Aeroplane("SLOW1", "Spain", 100.0, 5000.0)
    plane_fast = Aeroplane("FAST1", "Germany", 200.0, 5000.0)
    plane_equal_speed_higher = Aeroplane("HIGH1", "France", 200.0, 8000.0)

    assert plane_fast > plane_slow
    assert plane_slow < plane_fast
    assert plane_equal_speed_higher > plane_fast
    assert plane_fast < plane_equal_speed_higher

    plane_duplicate = Aeroplane("SLOW1", "Spain", 100.0, 5000.0)
    assert plane_slow == plane_duplicate

    # Проверка сравнения с некорректным типом данных
    assert plane_slow.__lt__(123) is NotImplemented
    assert plane_slow.__gt__(123) is NotImplemented
    assert plane_slow.__eq__(123) is NotImplemented


def test_cast_to_object_list():
    """Проверяет парсинг сырых списков от API в объекты (включая битые данные)."""
    raw_data = [
        [
            "4b1812",
            "SWR438A ",
            "Switzerland",
            1766,
            1766,
            -0.01,
            51.08,
            4267.2,
            False,
            189.7,
        ],
        [
            "46b828",
            "AEE9PM  ",
            "Greece",
            1785,
            1785,
            3.39,
            36.64,
            10668.0,
            False,
            229.96,
        ],
        ["broken_row"],  # Битая строка для проверки IndexError
    ]

    planes = Aeroplane.cast_to_object_list(raw_data)
    assert len(planes) == 2
    assert planes[0].callsign == "SWR438A"
    assert planes[1].origin_country == "Greece"

    # Проверка пустого списка
    assert Aeroplane.cast_to_object_list([]) == []


# 2. ТЕСТЫ ДЛЯ ФУНКЦИЙ ФИЛЬТРАЦИИ И СОРТИРОВКИ (utils.py)


@pytest.fixture
def sample_planes():
    return [
        Aeroplane("AAA", "Spain", 150.0, 3000.0),
        Aeroplane("BBB", "Germany", 250.0, 9000.0),
        Aeroplane("CCC", "Spain", 200.0, 6000.0),
    ]


def test_filter_aeroplanes(sample_planes):
    result = filter_aeroplanes(sample_planes, ["spain"])
    assert len(result) == 2
    assert result[0].callsign == "AAA"
    assert len(filter_aeroplanes(sample_planes, [])) == 3


def test_sort_aeroplanes_by_altitude(sample_planes):
    sorted_list = sort_aeroplanes_by_altitude_desc(sample_planes)
    assert sorted_list[0].callsign == "BBB"
    assert sorted_list[1].callsign == "CCC"


def test_get_top_aeroplanes(sample_planes):
    assert len(get_top_aeroplanes(sample_planes, 2)) == 2
    assert len(get_top_aeroplanes(sample_planes, 0)) == 0


# 3. ТЕСТЫ ДЛЯ КЛАССА JSONSAVER (Работа с файлами)


def test_json_saver_operations():
    test_filename = "test_aeroplanes.json"
    saver = JSONSaver(filename=test_filename)
    saver.clear_all_data()

    plane1 = Aeroplane("TEST1", "Russia", 300.0, 11000.0)

    saver.add_aeroplane(plane1)
    saver.add_aeroplane(plane1)  # Повторный вызов для проверки дубликатов
    saver.add_aeroplane("not_a_plane")  # Некорректный тип данных

    russia_planes = saver.get_aeroplanes_by_country("Russia")
    assert len(russia_planes) == 1

    saver.delete_aeroplane(plane1)
    saver.delete_aeroplane("not_a_plane")  # Некорректный тип данных
    assert len(saver.get_aeroplanes_by_country("Russia")) == 0

    saver.clear_all_data()
    if os.path.exists(saver.file_path):
        os.remove(saver.file_path)


# 4. ТЕСТЫ ДЛЯ КЛАССА AEROPLANESAPI (Имитация запросов API через Mock)


@patch("requests.get")
def test_get_country_coordinates_success(mock_get):
    """Имитирует успешный ответ от Nominatim."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = [{"boundingbox": ["40", "45", "-5", "0"]}]
    mock_get.return_value = mock_response

    api = AeroplanesAPI()
    coords = api.get_country_coordinates("Spain")
    assert coords == ["40", "45", "-5", "0"]
    assert api.last_status_code == 200


@patch("requests.get")
def test_get_country_coordinates_failure(mock_get):
    """Имитирует ошибку сети (RequestException) при запросе к Nominatim."""
    import requests

    mock_get.side_effect = requests.RequestException("Network Error")

    api = AeroplanesAPI()
    coords = api.get_country_coordinates("Spain")
    assert coords is None


@patch.object(AeroplanesAPI, "get_country_coordinates")
@patch("src.api.OpenSkyApi")
def test_get_aeroplanes_success(mock_opensky_class, mock_get_coords):
    """Имитирует успешное получение самолетов через OpenSkyApi клиент."""
    mock_get_coords.return_value = ["40", "45", "-5", "0"]

    # Настраиваем фейковый объект ответа библиотеки OpenSky
    mock_client_instance = MagicMock()
    mock_response = MagicMock()

    mock_state = MagicMock()
    mock_state.icao24 = "12345"
    mock_state.callsign = "TEST_CALL"
    mock_state.origin_country = "Spain"
    mock_state.baro_altitude = 5000.0
    mock_state.velocity = 200.0

    mock_response.states = [mock_state]
    mock_client_instance.get_states.return_value = mock_response
    mock_opensky_class.return_value = mock_client_instance

    api = AeroplanesAPI()
    api.opensky_client = mock_client_instance  # Подменяем клиент на фейковый

    planes = api.get_aeroplanes("Spain")
    assert len(planes) == 1
    assert planes[0][0] == "12345"
    assert planes[0][1] == "TEST_CALL"


@patch.object(AeroplanesAPI, "get_country_coordinates")
def test_get_aeroplanes_no_coords(mock_get_coords):
    """Проверяет поведение метода, если координаты страны не найдены."""
    mock_get_coords.return_value = None
    api = AeroplanesAPI()
    assert api.get_aeroplanes("UnknownCountry") is None
