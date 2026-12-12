"""Environment-based configuration for a Bitcoin Core JSON-RPC endpoint."""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class RpcConfig:
    url: str = "http://127.0.0.1:18443/"
    username: str = "rpcuser"
    password: str = ""
    timeout: float = 10.0

    @classmethod
    def from_env(cls) -> "RpcConfig":
        raw_timeout = os.getenv("BITCOIN_RPC_TIMEOUT", "10")
        try:
            timeout = float(raw_timeout)
        except ValueError as exc:
            raise ValueError("BITCOIN_RPC_TIMEOUT must be a number") from exc
        if timeout <= 0:
            raise ValueError("BITCOIN_RPC_TIMEOUT must be greater than zero")
        return cls(
            url=os.getenv("BITCOIN_RPC_URL", cls.url),
            username=os.getenv("BITCOIN_RPC_USER", cls.username),
            password=os.getenv("BITCOIN_RPC_PASSWORD", cls.password),
            timeout=timeout,
        )
