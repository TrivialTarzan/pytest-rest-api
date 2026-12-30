import requests


class ApiClient:
    def __init__(self, base_url: str):
        self.base_url = base_url

    def get(
        self, endpoint: str, headers: dict | None = None, payload: dict | None = None
    ):
        url = f"{self.base_url}{endpoint}"
        try:
            response = requests.get(url, headers=headers, data=payload)
            response.raise_for_status()
        except requests.RequestException as e:
            print(f"GET request failed: {e}")
            raise
        return response

    def post(
        self, endpoint: str, headers: dict | None = None, payload: dict | None = None
    ):
        url = f"{self.base_url}{endpoint}"
        try:
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
        except requests.RequestException as e:
            print(f"POST request failed: {e}")
            raise
        return response

    def patch(
        self, endpoint: str, headers: dict | None = None, payload: dict | None = None
    ):
        url = f"{self.base_url}{endpoint}"
        try:
            response = requests.patch(url, headers=headers, json=payload)
            response.raise_for_status()
        except requests.RequestException as e:
            print(f"PATCH request failed: {e}")
            raise
        return response

    def put(self, endpoint: str, data: dict | None = None):
        url = f"{self.base_url}{endpoint}"
        try:
            response = requests.put(url, json=data)
            response.raise_for_status()
        except requests.RequestException as e:
            print(f"PUT request failed: {e}")
            raise
        return response

    def delete(self, endpoint: str, headers: dict | None = None):
        url = f"{self.base_url}{endpoint}"
        try:
            response = requests.delete(url, headers=headers)
            response.raise_for_status()
        except requests.RequestException as e:
            print(f"DELETE request failed: {e}")
            raise
        return response
