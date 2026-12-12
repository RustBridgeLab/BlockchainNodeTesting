# Test Plan — Blockchain Node Testing

## Objective

Verify that a Bitcoin Core Regtest node exposes a reachable and structurally valid
JSON-RPC interface, reports the expected chain, and returns consistent genesis-block
and network metadata.

## Scope

| Area | Coverage | Test type |
|---|---|---|
| RPC request construction | JSON body, method, params, Basic Auth | Unit |
| RPC error handling | Node error and malformed response | Unit |
| Node chain identity | `getblockchaininfo` reports `regtest` | Integration |
| Chain metadata | Height and best block hash fields | Integration |
| Genesis block | Height-zero hash and block structure | Integration |
| Network metadata | Version and connection count | Integration |
| Peer response | List and peer record structure | Integration |

## Preconditions

- Python 3.10+
- Dependencies installed with `python -m pip install -e ".[dev]"`
- For integration tests: a running Bitcoin Core Regtest node with JSON-RPC enabled
- RPC credentials supplied through environment variables

## Execution

- Unit: `pytest -m "not integration" -v`
- Integration: `pytest -m integration -v`
- Evidence: `pytest -v --junitxml=reports/junit.xml`

## Entry / exit criteria

Entry: source installed, configuration valid, and (for integration) RPC endpoint reachable.

Exit: all selected tests pass, or failures are recorded with reproducible diagnostics.
A passing result is limited to the checks in this plan; it is not a full consensus audit.
