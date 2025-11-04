"""
Модуль для работы с HTTP-запросами
"""
import requests
from typing import Optional, Dict, Any
from requests.exceptions import RequestException


def get(url: str, params: Optional[Dict[str, Any]] = None, timeout: int = 10, 
        headers: Optional[Dict[str, str]] = None, raise_for_status: bool = True) -> requests.Response:
    """
    Выполняет GET запрос к указанному URL с базовой проверкой статуса
    
    Args:
        url: URL для запроса
        params: Опциональные параметры запроса (query string)
        timeout: Таймаут запроса в секундах (по умолчанию 10)
        headers: Опциональные заголовки запроса
        raise_for_status: Если True, выбрасывает исключение при неуспешном статус-коде (по умолчанию True)
    
    Returns:
        Response: Объект ответа requests
    
    Raises:
        RequestException: При ошибке выполнения запроса или при неуспешном статус-коде (если raise_for_status=True)
    """
    try:
        response = requests.get(url, params=params, timeout=timeout, headers=headers)
        
        # Базовая проверка статуса (если включена)
        if raise_for_status:
            response.raise_for_status()
        
        return response
        
    except requests.exceptions.Timeout:
        raise RequestException(f"Превышено время ожидания ({timeout} секунд) для URL: {url}")
    except requests.exceptions.ConnectionError:
        raise RequestException(f"Ошибка подключения к URL: {url}")
    except requests.exceptions.HTTPError as e:
        status_code = getattr(e.response, 'status_code', 'неизвестный')
        raise RequestException(f"HTTP ошибка {status_code}: {e}")
    except RequestException as e:
        raise RequestException(f"Ошибка при выполнении запроса: {e}")

