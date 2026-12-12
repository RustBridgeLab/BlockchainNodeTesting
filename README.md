# Blockchain Node Testing

A practical test framework for validating blockchain node connectivity, JSON-RPC behavior,
chain metadata, block integrity, and peer-network health.

**RustBridgeLab · Project 02 · Blockchain Infrastructure Testing**

## What this project demonstrates

- JSON-RPC client implementation with Basic Authentication and structured error handling
- Automated node health and blockchain integrity checks
- Unit tests that run without a blockchain node
- Optional integration tests against a real Bitcoin Core Regtest node
- CI with formatting/lint checks and test execution
- JUnit XML output for test evidence

## Architecture

```text
pytest
  ├── Unit tests
  │    └── RPC client (mock HTTP server)
  └── Integration tests
       └── JSON-RPC client
            └── Bitcoin Core node (Regtest)
```

## Requirements

- Python 3.10+
- `pytest`
- Optional: Bitcoin Core with RPC enabled (Regtest recommended)

## Quick start: unit tests

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

python -m pip install -e ".[dev]"
pytest -m "not integration" -v
```

## Run against a real Bitcoin Core node

Start Bitcoin Core in Regtest mode with RPC enabled. For example:

```bash
bitcoind -regtest -server \
  -rpcuser=rpcuser \
  -rpcpassword=change-this-password \
  -rpcbind=127.0.0.1 \
  -rpcallowip=127.0.0.1
```

On Windows, run `bitcoind.exe` with the equivalent arguments.

Set the connection variables:

```bash
# Linux/macOS
export BITCOIN_RPC_URL=http://127.0.0.1:18443/
export BITCOIN_RPC_USER=rpcuser
export BITCOIN_RPC_PASSWORD=change-this-password
export BITCOIN_RPC_TIMEOUT=10
```

PowerShell:

```powershell
$env:BITCOIN_RPC_URL = "http://127.0.0.1:18443/"
$env:BITCOIN_RPC_USER = "rpcuser"
$env:BITCOIN_RPC_PASSWORD = "change-this-password"
$env:BITCOIN_RPC_TIMEOUT = "10"
```

Run the integration suite:

```bash
pytest -m integration -v
```

The integration suite is read-only: it queries node metadata, the active chain,
block height, the genesis block, and peer information. It does not mine blocks,
send transactions, or modify the node.

## Test evidence

Generate a machine-readable JUnit report:

```bash
pytest -v --junitxml=reports/junit.xml
```

The `reports/` directory is ignored by Git except for its placeholder. Never commit
RPC passwords, wallet credentials, private keys, or `.env` files.

## Configuration

| Variable | Default | Description |
|---|---|---|
| `BITCOIN_RPC_URL` | `http://127.0.0.1:18443/` | Node RPC endpoint |
| `BITCOIN_RPC_USER` | `rpcuser` | RPC username |
| `BITCOIN_RPC_PASSWORD` | empty | RPC password |
| `BITCOIN_RPC_TIMEOUT` | `10` | Request timeout in seconds |

The default port shown is Bitcoin Core Regtest. Mainnet commonly uses a different port.
Use a dedicated test node, not a production wallet-bearing node.

## Current scope and limitations

- Bitcoin Core JSON-RPC is the first supported adapter.
- Tests are read-only and intended for local or controlled test environments.
- A successful RPC response proves interface availability, not consensus correctness
  or full protocol compliance.
- Peer-count expectations depend on the test topology; this suite checks response
  structure rather than requiring a minimum number of peers.

## Roadmap

1. Bitcoin Core Regtest integration baseline
2. Structured JSON test reports and failure diagnostics
3. Multi-node synchronization and peer-connectivity scenarios
4. Reorg, restart, and recovery testing in isolated environments
5. Additional node adapters and Rust-based test utilities

## Project structure

```text
src/blockchain_node_testing/
  __init__.py
  config.py
  rpc.py
tests/
  unit/
    test_rpc_client.py
  integration/
    test_node_health.py
docs/
  TEST_PLAN.md
  TEST_REPORT_TEMPLATE.md
.github/workflows/
  ci.yml
```

## License

MIT. See [LICENSE](LICENSE).
