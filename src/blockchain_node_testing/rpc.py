"""Small standard-library JSON-RPC client for Bitcoin Core-compatible nodes."""

import base64
import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .config import RpcConfig


class RpcTransportError(RuntimeError):
    """Network, HTTP, or response-decoding failure."""


class RpcResponseError(RuntimeError):
    """A JSON-RPC error returned by the node."""

    def __init__(self, code: int | None, message: str):
        self.code = code
        self.message = message
        super().__init__(f"JSON-RPC error {code}: {message}")


class BitcoinRpcClient:
    def __init__(self, config: RpcConfig):
        self.config = config
        self._request_id = 0

    def call(self, method: str, *params: Any) -> Any:
        if not method or not isinstance(method, str):
            raise ValueError("method must be a non-empty string")

        self._request_id += 1
        payload = json.dumps({
            "jsonrpc": "1.0",
            "id": self._request_id,
            "method": method,
            "params": list(params),
        }).encode("utf-8")

        token = base64.b64encode(
            f"{self.config.username}:{self.config.password}".encode("utf-8")
        ).decode("ascii")
        request = Request(
            self.config.url,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Basic {token}",
            },
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.config.timeout) as response:
                body = response.read().decode("utf-8")
        except HTTPError as exc:
            # Bitcoin Core may return HTTP 401 for authentication failures.
            raise RpcTransportError(f"HTTP {exc.code} from node RPC endpoint") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise RpcTransportError(f"Unable to reach node RPC endpoint: {exc}") from exc

        try:
            decoded = json.loads(body)
        except json.JSONDecodeError as exc:
            raise RpcTransportError("Node returned invalid JSON") from exc

        if not isinstance(decoded, dict) or "result" not in decoded or "error" not in decoded:
            raise RpcTransportError("Node returned an unexpected JSON-RPC response")

        error = decoded["error"]
        if error is not None:
            raise RpcResponseError(error.get("code"), error.get("message", "Unknown error"))
        return decoded["result"]
