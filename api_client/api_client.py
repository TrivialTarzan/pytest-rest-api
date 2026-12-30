import requests


class ApiClient:
    def __init__(self, base_url: str, timeout: float = 30):
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()

    def set_token(self, token: str):
        self.session.headers["Authorization"] = f"Bearer {token}"

    def _request(
        self, method: str, endpoint: str, payload: dict | None = None
    ) -> requests.Response:
        response = self.session.request(
            method, f"{self.base_url}{endpoint}", json=payload, timeout=self.timeout
        )
        response.raise_for_status()
        return response

    def get(self, endpoint: str):
        return self._request("GET", endpoint)

    def post(self, endpoint: str, payload: dict | None = None):
        return self._request("POST", endpoint, payload)

    def put(self, endpoint: str, payload: dict | None = None):
        return self._request("PUT", endpoint, payload)

    def patch(self, endpoint: str, payload: dict | None = None):
        return self._request("PATCH", endpoint, payload)

    def delete(self, endpoint: str):
        return self._request("DELETE", endpoint)
