import requests
from typing import Optional, Dict, Any
from colorama import init, Fore, Back, Style
import json
from urllib.parse import quote
from http_client import get as http_get
from requests.exceptions import RequestException

# Инициализация colorama для Windows
init(autoreset=True)


def get_request(url: str, headers: Optional[Dict[str, str]] = None, params: Optional[Dict[str, Any]] = None) -> None:
    """
    Выполняет GET запрос к указанному URL
    
    Args:
        url: URL для запроса
        headers: Опциональные заголовки запроса
        params: Опциональные параметры запроса (query string)
    """
    print(f"\n{'='*60}")
    print(f"GET запрос к: {url}")
    print(f"{'='*60}")
    
    try:
        response = http_get(url, params=params, headers=headers)
        
        print(f"\nСтатус код: {response.status_code}")
        print(f"Заголовки ответа:")
        for key, value in response.headers.items():
            print(f"  {key}: {value}")
        
        print(f"\nТело ответа:")
        try:
            # Пытаемся вывести как JSON, если возможно
            json_data = response.json()
            print(json.dumps(json_data, indent=2, ensure_ascii=False))
        except:
            # Если не JSON, выводим как текст
            print(response.text)
            
    except requests.exceptions.RequestException as e:
        print(f"Ошибка при выполнении запроса: {e}")


def post_request(url: str, data: Optional[Dict[str, Any]] = None, 
                 json_data: Optional[Dict[str, Any]] = None, 
                 headers: Optional[Dict[str, str]] = None) -> None:
    """
    Выполняет POST запрос к указанному URL
    
    Args:
        url: URL для запроса
        data: Данные для отправки (form-data)
        json_data: JSON данные для отправки
        headers: Опциональные заголовки запроса
    """
    print(f"\n{'='*60}")
    print(f"POST запрос к: {url}")
    print(f"{'='*60}")
    
    if data and json_data:
        print("Внимание: указаны и data, и json_data. Используется json_data.")
        data = None
    
    try:
        if json_data:
            response = requests.post(url, json=json_data, headers=headers)
            print(f"Отправка JSON данных: {json_data}")
        elif data:
            response = requests.post(url, data=data, headers=headers)
            print(f"Отправка form-data: {data}")
        else:
            response = requests.post(url, headers=headers)
            print("Отправка пустого POST запроса")
        
        print(f"\nСтатус код: {response.status_code}")
        print(f"Заголовки ответа:")
        for key, value in response.headers.items():
            print(f"  {key}: {value}")
        
        print(f"\nТело ответа:")
        try:
            # Пытаемся вывести как JSON, если возможно
            json_response = response.json()
            print(json.dumps(json_response, indent=2, ensure_ascii=False))
        except:
            # Если не JSON, выводим как текст
            print(response.text)
            
    except requests.exceptions.RequestException as e:
        print(f"Ошибка при выполнении запроса: {e}")


def get_request_by_country(url: str, country: str, headers: Optional[Dict[str, str]] = None) -> None:
    """
    Выполняет GET запрос к указанному URL с параметром country
    
    Args:
        url: URL для запроса
        country: Параметр country для передачи в запрос
        headers: Опциональные заголовки запроса
    """
    try:
        # Проверяем и исправляем URL для REST Countries API
        url = url.strip()
        if 'restcountries.com' in url:
            # Если базовый URL, формируем правильный endpoint
            if url.endswith('restcountries.com') or url.endswith('restcountries.com/'):
                # Используем v3.1 API для поиска по имени
                # Кодируем имя страны для URL
                country_encoded = quote(country)
                url = f"https://restcountries.com/v3.1/name/{country_encoded}"
                params = {}
            elif '/v3.1/name/' in url or '/v3/name/' in url:
                # URL уже правильный, передаем параметр в путь
                params = {}
            else:
                # Если указан другой endpoint, используем query параметр
                params = {"name": country}
        else:
            # Для других API используем query параметр
            params = {"country": country}
        
        response = http_get(url, params=params, headers=headers, raise_for_status=False)
        
        # Проверяем успешность ответа
        if response.status_code != 200:
            print(f"{Fore.RED}{Style.BRIGHT}Ошибка: Сервер вернул код {response.status_code}{Style.RESET_ALL}")
            try:
                error_data = response.json()
                print(f"{Fore.WHITE}Детали ошибки:{Style.RESET_ALL}")
                print_country_info(error_data) if isinstance(error_data, dict) else print(f"{Fore.WHITE}{response.text}{Style.RESET_ALL}")
            except:
                print(f"{Fore.WHITE}{response.text}{Style.RESET_ALL}")
            return
        
        try:
            # Пытаемся вывести как JSON, если возможно
            json_data = response.json()
            
            # Проверяем, что данные не пустые
            if not json_data:
                print(f"{Fore.YELLOW}Данные о стране не найдены{Style.RESET_ALL}")
                return
            
            # Если это список, обрабатываем каждый элемент
            if isinstance(json_data, list):
                if len(json_data) == 0:
                    print(f"{Fore.YELLOW}Данные о стране не найдены{Style.RESET_ALL}")
                    return
                for idx, item in enumerate(json_data, 1):
                    if idx > 1:
                        print(f"\n{Fore.CYAN}{'─'*70}{Style.RESET_ALL}\n")
                    if isinstance(item, dict):
                        print_country_info(item)
                    else:
                        print(f"{Fore.YELLOW}Неожиданный формат данных{Style.RESET_ALL}")
            elif isinstance(json_data, dict):
                # Если это словарь, выводим красиво
                print_country_info(json_data)
            else:
                print(f"{Fore.YELLOW}Неожиданный формат ответа{Style.RESET_ALL}")
                
        except json.JSONDecodeError:
            # Проверяем, не является ли ответ HTML
            content_type = response.headers.get('content-type', '').lower()
            if 'html' in content_type or response.text.strip().startswith('<!'):
                print(f"{Fore.RED}{Style.BRIGHT}Ошибка: Сервер вернул HTML вместо JSON{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}Возможно, указан неправильный URL.{Style.RESET_ALL}")
                print(f"{Fore.CYAN}Для REST Countries API используйте:{Style.RESET_ALL}")
                print(f"{Fore.WHITE}https://restcountries.com/v3.1/name/{country}{Style.RESET_ALL}")
                print(f"{Fore.WHITE}или просто введите базовый URL: https://restcountries.com{Style.RESET_ALL}")
            else:
                print(f"{Fore.RED}{Style.BRIGHT}Ошибка: Ответ не является валидным JSON{Style.RESET_ALL}")
                print(f"{Fore.WHITE}Ответ сервера:{Style.RESET_ALL}")
                print(f"{Fore.WHITE}{response.text[:500]}{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}{Style.BRIGHT}Ошибка при обработке данных: {e}{Style.RESET_ALL}")
            print(f"{Fore.WHITE}Ответ сервера:{Style.RESET_ALL}")
            print(f"{Fore.WHITE}{response.text[:500]}{Style.RESET_ALL}")
        
    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}{Style.BRIGHT}❌ Ошибка при выполнении запроса: {e}{Style.RESET_ALL}")


def get_random_dog() -> None:
    """
    Выполняет GET запрос к Dog API для получения случайного изображения собаки
    """
    url = "https://dog.ceo/api/breeds/image/random"
    
    print(f"\n{Fore.CYAN}{'='*70}")
    print(f"{Fore.YELLOW}{Style.BRIGHT}🐕 СЛУЧАЙНАЯ СОБАКА")
    print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}\n")
    
    try:
        response = http_get(url)
        
        # Статус код с цветом
        status_color = Fore.GREEN if 200 <= response.status_code < 300 else Fore.RED
        print(f"{Fore.WHITE}Статус код: {status_color}{Style.BRIGHT}{response.status_code}{Style.RESET_ALL}\n")
        
        if response.status_code == 200:
            try:
                json_data = response.json()
                
                # Проверяем структуру ответа Dog API
                if isinstance(json_data, dict) and 'message' in json_data:
                    image_url = json_data['message']
                    status = json_data.get('status', '')
                    
                    print(f"{Fore.CYAN}{Style.BRIGHT}Ссылка на изображение:{Style.RESET_ALL}")
                    print(f"{Fore.GREEN}{image_url}{Style.RESET_ALL}\n")
                    
                    if status:
                        print(f"{Fore.CYAN}{Style.BRIGHT}Статус:{Style.RESET_ALL} {Fore.WHITE}{status}{Style.RESET_ALL}\n")
                else:
                    print(f"{Fore.YELLOW}Неожиданный формат ответа{Style.RESET_ALL}")
                    print(f"{Fore.WHITE}{json.dumps(json_data, indent=2, ensure_ascii=False)}{Style.RESET_ALL}")
                    
            except json.JSONDecodeError:
                print(f"{Fore.RED}{Style.BRIGHT}Ошибка: Ответ не является валидным JSON{Style.RESET_ALL}")
                print(f"{Fore.WHITE}{response.text[:500]}{Style.RESET_ALL}")
        else:
            print(f"{Fore.RED}{Style.BRIGHT}Ошибка: Не удалось получить изображение собаки{Style.RESET_ALL}")
            try:
                error_data = response.json()
                print(f"{Fore.WHITE}{json.dumps(error_data, indent=2, ensure_ascii=False)}{Style.RESET_ALL}")
            except:
                print(f"{Fore.WHITE}{response.text[:500]}{Style.RESET_ALL}")
        
        print(f"\n{Fore.CYAN}{'='*70}{Style.RESET_ALL}")
        
    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}{Style.BRIGHT}❌ Ошибка при выполнении запроса: {e}{Style.RESET_ALL}")


def print_country_info(country_data: Dict[str, Any]) -> None:
    """
    Выводит информацию о стране в читаемом формате
    
    Args:
        country_data: Данные о стране из REST Countries API
    """
    # Основная информация
    name = country_data.get('name', {})
    translations = country_data.get('translations', {})
    
    # Пытаемся получить русское название
    if isinstance(translations, dict) and 'rus' in translations:
        rus_translation = translations['rus']
        if isinstance(rus_translation, dict):
            country_name = rus_translation.get('common', '')
            official_name_rus = rus_translation.get('official', '')
        else:
            country_name = str(rus_translation)
            official_name_rus = ''
    else:
        country_name = ''
        official_name_rus = ''
    
    # Если русского перевода нет, используем английское название
    if not country_name:
        if isinstance(name, dict):
            country_name = name.get('common') or name.get('official') or 'Не указано'
            official_name_en = name.get('official', '')
        else:
            country_name = str(name)
            official_name_en = ''
    
    print(f"{Fore.CYAN}{Style.BRIGHT}Страна:{Style.RESET_ALL} {Fore.GREEN}{country_name}{Style.RESET_ALL}")
    
    # Официальное название
    if official_name_rus:
        print(f"{Fore.CYAN}{Style.BRIGHT}Официальное название:{Style.RESET_ALL} {Fore.WHITE}{official_name_rus}{Style.RESET_ALL}")
    elif isinstance(name, dict):
        official_name_en = name.get('official', '')
        if official_name_en and official_name_en != country_name:
            print(f"{Fore.CYAN}{Style.BRIGHT}Официальное название:{Style.RESET_ALL} {Fore.WHITE}{official_name_en}{Style.RESET_ALL}")
    
    print()  # Пустая строка для читаемости
    
    # Столица
    capital = country_data.get('capital', [])
    if capital:
        capitals = ', '.join(capital) if isinstance(capital, list) else str(capital)
        print(f"{Fore.CYAN}{Style.BRIGHT}Столица:{Style.RESET_ALL} {Fore.GREEN}{capitals}{Style.RESET_ALL}")
        print()
    
    # Языки
    languages = country_data.get('languages', {})
    if languages:
        if isinstance(languages, dict):
            lang_list = ', '.join(languages.values())
        elif isinstance(languages, list):
            lang_list = ', '.join(str(lang) for lang in languages)
        else:
            lang_list = str(languages)
        print(f"{Fore.CYAN}{Style.BRIGHT}Языки:{Style.RESET_ALL} {Fore.GREEN}{lang_list}{Style.RESET_ALL}")
        print()
    
    # Население
    population = country_data.get('population')
    if population:
        formatted_pop = f"{population:,}".replace(',', ' ')
        print(f"{Fore.CYAN}{Style.BRIGHT}Население:{Style.RESET_ALL} {Fore.YELLOW}{formatted_pop}{Style.RESET_ALL}")
        print()
    
    # Регион
    region = country_data.get('region')
    if region:
        print(f"{Fore.CYAN}{Style.BRIGHT}Регион:{Style.RESET_ALL} {Fore.GREEN}{region}{Style.RESET_ALL}")
        print()
    
    # Субрегион
    subregion = country_data.get('subregion')
    if subregion:
        print(f"{Fore.CYAN}{Style.BRIGHT}Субрегион:{Style.RESET_ALL} {Fore.GREEN}{subregion}{Style.RESET_ALL}")
        print()
    
    # Площадь
    area = country_data.get('area')
    if area:
        formatted_area = f"{area:,.0f}".replace(',', ' ')
        print(f"{Fore.CYAN}{Style.BRIGHT}Площадь:{Style.RESET_ALL} {Fore.YELLOW}{formatted_area} км²{Style.RESET_ALL}")
        print()
    
    # Валюта
    currencies = country_data.get('currencies', {})
    if currencies:
        currency_list = []
        for code, currency_info in currencies.items():
            if isinstance(currency_info, dict):
                currency_name = currency_info.get('name', code)
                currency_symbol = currency_info.get('symbol', '')
                if currency_symbol:
                    currency_list.append(f"{currency_name} ({currency_symbol})")
                else:
                    currency_list.append(currency_name)
            else:
                currency_list.append(str(currency_info))
        print(f"{Fore.CYAN}{Style.BRIGHT}Валюта:{Style.RESET_ALL} {Fore.GREEN}{', '.join(currency_list)}{Style.RESET_ALL}")
        print()
    
    # Часовые пояса
    timezones = country_data.get('timezones', [])
    if timezones:
        tz_list = ', '.join(timezones) if isinstance(timezones, list) else str(timezones)
        print(f"{Fore.CYAN}{Style.BRIGHT}Часовые пояса:{Style.RESET_ALL} {Fore.WHITE}{tz_list}{Style.RESET_ALL}")
        print()
    
    # Код страны
    cca2 = country_data.get('cca2')
    cca3 = country_data.get('cca3')
    if cca2 or cca3:
        codes = []
        if cca2:
            codes.append(f"ISO 3166-1 alpha-2: {cca2}")
        if cca3:
            codes.append(f"ISO 3166-1 alpha-3: {cca3}")
        if codes:
            print(f"{Fore.CYAN}{Style.BRIGHT}Код страны:{Style.RESET_ALL} {Fore.WHITE}{', '.join(codes)}{Style.RESET_ALL}")
            print()
    
    # Телефонный код
    calling_code = country_data.get('idd', {})
    if isinstance(calling_code, dict):
        root = calling_code.get('root', '')
        suffixes = calling_code.get('suffixes', [])
        if root and suffixes:
            codes_str = ', '.join(f"{root}{suffix}" for suffix in suffixes[:3])
            print(f"{Fore.CYAN}{Style.BRIGHT}Телефонный код:{Style.RESET_ALL} {Fore.WHITE}{codes_str}{Style.RESET_ALL}")
            print()
    
    # Доменная зона
    tld = country_data.get('tld', [])
    if tld:
        tld_list = ', '.join(tld) if isinstance(tld, list) else str(tld)
        print(f"{Fore.CYAN}{Style.BRIGHT}Доменная зона:{Style.RESET_ALL} {Fore.WHITE}{tld_list}{Style.RESET_ALL}")
        print()
    
    # Независимость
    independent = country_data.get('independent')
    if independent is not None:
        status = "Да" if independent else "Нет"
        print(f"{Fore.CYAN}{Style.BRIGHT}Независимое государство:{Style.RESET_ALL} {Fore.MAGENTA}{status}{Style.RESET_ALL}")
        print()
    
    # Флаг (ссылка на изображение)
    flags = country_data.get('flags', {})
    
    if isinstance(flags, dict):
        # Приоритет: PNG ссылка, затем SVG
        flag_url = flags.get('png') or flags.get('svg')
        if flag_url:
            print(f"{Fore.CYAN}{Style.BRIGHT}Флаг:{Style.RESET_ALL} {Fore.WHITE}{flag_url}{Style.RESET_ALL}")
        elif flags.get('alt'):
            print(f"{Fore.CYAN}{Style.BRIGHT}Флаг:{Style.RESET_ALL} {Fore.WHITE}{flags.get('alt')}{Style.RESET_ALL}")


def print_json_formatted(data: Dict[str, Any], indent: int = 2) -> None:
    """
    Выводит JSON данные в красивом цветном формате
    
    Args:
        data: Данные для вывода
        indent: Отступ для форматирования
    """
    if not isinstance(data, dict):
        print(f"{Fore.WHITE}{json.dumps(data, indent=indent, ensure_ascii=False)}{Style.RESET_ALL}")
        return
    
    for key, value in data.items():
        # Красивое форматирование ключей и значений
        key_color = Fore.CYAN
        value_color = Fore.WHITE
        
        if isinstance(value, str):
            value_color = Fore.GREEN
        elif isinstance(value, (int, float)):
            value_color = Fore.YELLOW
        elif isinstance(value, bool):
            value_color = Fore.MAGENTA
        elif isinstance(value, dict):
            print(f"{' ' * indent}{key_color}{Style.BRIGHT}{key}:{Style.RESET_ALL}")
            print_json_formatted(value, indent + 2)
            continue
        elif isinstance(value, list):
            print(f"{' ' * indent}{key_color}{Style.BRIGHT}{key}:{Style.RESET_ALL}")
            for item in value:
                if isinstance(item, dict):
                    print_json_formatted(item, indent + 2)
                else:
                    print(f"{' ' * (indent + 2)}{value_color}{item}{Style.RESET_ALL}")
            continue
        
        # Вывод ключа и значения
        formatted_value = json.dumps(value, ensure_ascii=False) if not isinstance(value, str) else value
        print(f"{' ' * indent}{key_color}{Style.BRIGHT}{key}:{Style.RESET_ALL} {value_color}{formatted_value}{Style.RESET_ALL}")


def main():
    """
    Главная функция для выбора типа запроса
    """
    print("\n" + "="*60)
    print("ТЕСТОВЫЙ МОДУЛЬ ДЛЯ API ЗАПРОСОВ")
    print("="*60)
    print("\nВыберите тип запроса:")
    print("1. GET запрос")
    print("2. POST запрос")
    print("3. GET запрос с параметром country")
    print("4. Случайная собака")
    print("0. Выход")
    
    choice = input("\nВаш выбор: ").strip()
    
    if choice == "0":
        print("Выход из программы.")
        return
    elif choice == "1":
        url = input("Введите URL для GET запроса: ").strip()
        if not url:
            print("URL не может быть пустым!")
            return
        
        # Опциональные параметры
        params_input = input("Введите параметры запроса (query string, например: key1=value1&key2=value2) или Enter для пропуска: ").strip()
        params = None
        if params_input:
            params = {}
            for param in params_input.split('&'):
                if '=' in param:
                    key, value = param.split('=', 1)
                    params[key.strip()] = value.strip()
        
        get_request(url, params=params)
        
    elif choice == "2":
        url = input("Введите URL для POST запроса: ").strip()
        if not url:
            print("URL не может быть пустым!")
            return
        
        data_type = input("Тип данных (1 - JSON, 2 - form-data, Enter - пустой запрос): ").strip()
        
        data = None
        json_data = None
        
        if data_type == "1":
            json_input = input("Введите JSON данные (например: {\"key\": \"value\"}) или Enter для пропуска: ").strip()
            if json_input:
                try:
                    json_data = json.loads(json_input)
                except json.JSONDecodeError:
                    print("Ошибка: неверный формат JSON!")
                    return
        elif data_type == "2":
            form_input = input("Введите form-data (например: key1=value1&key2=value2) или Enter для пропуска: ").strip()
            if form_input:
                data = {}
                for param in form_input.split('&'):
                    if '=' in param:
                        key, value = param.split('=', 1)
                        data[key.strip()] = value.strip()
        
        post_request(url, data=data, json_data=json_data)
        
    elif choice == "3":
        url = input("Введите URL для GET запроса: ").strip()
        if not url:
            print("URL не может быть пустым!")
            return
        
        country = input("Введите параметр country: ").strip()
        if not country:
            print("Параметр country не может быть пустым!")
            return
        
        get_request_by_country(url, country)
        
    elif choice == "4":
        get_random_dog()
        
    else:
        print("Неверный выбор!")


if __name__ == "__main__":
    main()
