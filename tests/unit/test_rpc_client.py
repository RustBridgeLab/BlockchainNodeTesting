import base64
import json
from unittest.mock import MagicMock, patch

import pytest

from blockchain_node_testing.config import RpcConfig
from blockchain_node_testing.rpc import (
    BitcoinRpcClient,
    RpcResponseError,
    RpcTransportError,
)


def client():
    return BitcoinRpcClient(RpcConfig(
        url="http://localhost:18443/",
        username="tester",
        password="secret",
        timeout=2,
    ))


@patch("blockchain_node_testing.rpc.urlopen")
def test_call_posts_json_rpc_with_basic_auth(mock_urlopen):
    response = MagicMock()
    response.__enter__.return_value.read.return_value = (
        b'{"result":{"chain":"regtest"},"error":null,"id":1}'
    )
    mock_urlopen.return_value = response

    result = client().call("getblockchaininfo")

    assert result == {"chain": "regtest"}
    request = mock_urlopen.call_args.args[0]
    assert request.get_method() == "POST"
    assert request.get_header("Content-type") == "application/json"
    expected = "Basic " + base64.b64encode(b"tester:secret").decode()
    assert request.get_header("Authorization") == expected
    payload = json.loads(request.data.decode())
    assert payload["method"] == "getblockchaininfo"
    assert payload["params"] == []


@patch("blockchain_node_testing.rpc.urlopen")
def test_rpc_error_is_exposed_as_structured_exception(mock_urlopen):
    response = MagicMock()
    response.__enter__.return_value.read.return_value = (
        b'{"result":null,"error":{"code":-8,"message":"Invalid parameter"},"id":1}'
    )
    mock_urlopen.return_value = response

    with pytest.raises(RpcResponseError, match="Invalid parameter") as error:
        client().call("getblockhash", -1)

    assert error.value.code == -8
    assert error.value.message == "Invalid parameter"


@patch("blockchain_node_testing.rpc.urlopen")
def test_invalid_json_is_transport_error(mock_urlopen):
    response = MagicMock()
    response.__enter__.return_value.read.return_value = b"not-json"
    mock_urlopen.return_value = response

    with pytest.raises(RpcTransportError, match="invalid JSON"):
        client().call("getblockchaininfo")


def test_empty_method_is_rejected():
    with pytest.raises(ValueError, match="non-empty"):
        client().call("")
