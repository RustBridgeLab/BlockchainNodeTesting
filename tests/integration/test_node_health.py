"""Read-only integration checks against a running Bitcoin Core Regtest node."""

import pytest

from blockchain_node_testing.config import RpcConfig
from blockchain_node_testing.rpc import BitcoinRpcClient, RpcTransportError

pytestmark = pytest.mark.integration

REGTEST_GENESIS_HASH = (
    "0f9188f13cb7b2c71f2a335e3a4fc328bf5beb436012afca590b1a11466e2206"
)


@pytest.fixture(scope="module")
def node():
    client = BitcoinRpcClient(RpcConfig.from_env())
    try:
        info = client.call("getblockchaininfo")
    except RpcTransportError as exc:
        pytest.fail(
            "Bitcoin Core RPC is unavailable. Start a Regtest node and configure "
            f"BITCOIN_RPC_* environment variables. Details: {exc}"
        )
    return client, info


def test_node_reports_regtest_chain(node):
    _, info = node
    assert info["chain"] == "regtest"


def test_blockchain_info_has_valid_height_and_best_hash(node):
    _, info = node
    assert isinstance(info["blocks"], int)
    assert info["blocks"] >= 0
    assert isinstance(info["bestblockhash"], str)
    assert len(info["bestblockhash"]) == 64


def test_genesis_block_hash_matches_regtest_network(node):
    client, _ = node
    assert client.call("getblockhash", 0) == REGTEST_GENESIS_HASH


def test_genesis_block_has_expected_structure(node):
    client, _ = node
    block_hash = client.call("getblockhash", 0)
    block = client.call("getblock", block_hash, 1)
    assert block["hash"] == REGTEST_GENESIS_HASH
    assert block["height"] == 0
    assert isinstance(block["tx"], list)
    assert len(block["tx"]) >= 1


def test_network_info_has_expected_fields(node):
    client, _ = node
    info = client.call("getnetworkinfo")
    assert isinstance(info["version"], int)
    assert isinstance(info["subversion"], str)
    assert isinstance(info["connections"], int)
    assert info["connections"] >= 0


def test_peer_info_is_a_list(node):
    client, _ = node
    peers = client.call("getpeerinfo")
    assert isinstance(peers, list)
    for peer in peers:
        assert isinstance(peer, dict)
        assert "id" in peer
        assert "connection_type" in peer or "addr" in peer
