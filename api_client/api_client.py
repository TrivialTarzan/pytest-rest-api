import requests


class ApiClient:
    def __init__(self, base_url: str, timeout: float = 30):
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()

    def _request(
        self,
        method: str,
        endpoint: str,
        headers: dict | None = None,
        payload: dict | None = None,
    ) -> requests.Response:
        response = self.session.request(
            method,
            f"{self.base_url}{endpoint}",
            headers=headers,
            json=payload,
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response

    def get(self, endpoint: str, headers: dict | None = None):
        return self._request("GET", endpoint, headers)

    def post(
        self, endpoint: str, headers: dict | None = None, payload: dict | None = None
    ):
        return self._request("POST", endpoint, headers, payload)

    def put(
        self, endpoint: str, headers: dict | None = None, payload: dict | None = None
    ):
        return self._request("PUT", endpoint, headers, payload)

    def patch(
        self, endpoint: str, headers: dict | None = None, payload: dict | None = None
    ):
        return self._request("PATCH", endpoint, headers, payload)

    def delete(self, endpoint: str, headers: dict | None = None):
        return self._request("DELETE", endpoint, headers)
