# gRPC Catalog — QA Automation Project

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![gRPC](https://img.shields.io/badge/gRPC-API-244c5a)](https://grpc.io/)
[![Protobuf](https://img.shields.io/badge/Protocol%20Buffers-proto3-4285F4)](https://protobuf.dev/)
[![pytest](https://img.shields.io/badge/pytest-9.2.0-0A9EDC?logo=pytest&logoColor=white)](https://pytest.org/)
[![Postman](https://img.shields.io/badge/Postman-API%20testing-FF6C37?logo=postman&logoColor=white)](https://www.postman.com/)
[![CI](https://github.com/occamablade/qa-grpc-catalog/actions/workflows/tests.yml/badge.svg?branch=master)](https://github.com/occamablade/qa-grpc-catalog/actions/workflows/tests.yml)

## Overview

A Python QA automation portfolio project demonstrating functional and integration testing of a gRPC product catalog service.

The project includes a lightweight gRPC server, a Protocol Buffers contract, a Python client, automated pytest tests, and a GitHub Actions workflow. It covers unary RPCs, server streaming, input validation, deadlines, and controlled error scenarios.

## Tech Stack

- Python 3.11
- gRPC (`grpcio`, `grpcio-tools`)
- Protocol Buffers (proto3)
- pytest
- Postman
- GitHub Actions

## API Methods

| RPC method | Type | Description |
|---|---|---|
| `GetProduct` | Unary | Returns a product by ID |
| `ListProducts` | Server streaming | Returns catalog products as a stream of messages |

## Test Coverage

| Scenario | Expected result |
|---|---|
| Get an existing product (`p1`, `p2`) | Correct product ID and name |
| Get a nonexistent product | `NOT_FOUND` |
| Get a product with an empty or whitespace-only ID | `INVALID_ARGUMENT` |
| Exceed a client deadline | `DEADLINE_EXCEEDED` |
| Stream a populated catalog | All expected products, without missing or duplicate items |
| Stream an empty catalog | No messages, successful `OK` status |
| Interrupt a stream after the first message | First product received, followed by `INTERNAL` |

The suite contains **9 test cases**, including parametrized scenarios and controlled fault injection using `monkeypatch`.

## Project Structure

```text
qa-grpc-catalog/
├── .github/
│   └── workflows/
│       └── tests.yml
├── catalog.proto
├── server.py
├── client.py
├── conftest.py
├── test_catalog.py
├── requirements.txt
├── .gitignore
└── README.md
```

`catalog_pb2.py` and `catalog_pb2_grpc.py` are generated from `catalog.proto` and are intentionally excluded from version control.

## Getting Started

### 1. Clone the repository

```powershell
git clone https://github.com/occamablade/qa-grpc-catalog.git
cd qa-grpc-catalog
```

### 2. Create a virtual environment and install dependencies

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Generate gRPC Python code

```powershell
.\.venv\Scripts\python.exe -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. catalog.proto
```

Regenerate these files whenever the `.proto` contract changes.

### 4. Run automated tests

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

No manually running server is required. The pytest fixture starts a real gRPC server on an available local port, creates a client stub, and shuts the server down after each test.

## Manual Testing

Start the server in a separate terminal:

```powershell
.\.venv\Scripts\python.exe server.py
```

The service listens on `127.0.0.1:50051`.

To try the Python client:

```powershell
.\.venv\Scripts\python.exe client.py
```

The client demonstrates the `NOT_FOUND` response by default. Change the requested ID to `p1` or `p2` to retrieve an existing product.

### Postman

1. Create a gRPC request.
2. Enter `grpc://127.0.0.1:50051` with TLS disabled.
3. Import `catalog.proto` under **Service definition**.
4. Select `CatalogService/GetProduct` and enter:

```json
{"id": "p1"}
```

5. Click **Invoke**. The expected response is:

```json
{"id": "p1", "name": "Combination Pliers"}
```

To test server streaming, select `CatalogService/ListProducts` and send `{}`. The server returns two separate product messages.

## CI/CD

GitHub Actions runs the test suite on pushes, pull requests, and manual workflow dispatches. It installs the pinned dependencies, generates the gRPC Python code from the contract, and executes pytest on an Ubuntu runner with Python 3.11.

## Author

Ivan Bezborodnikov — QA Automation Engineer (Python)

[![GitHub](https://img.shields.io/badge/GitHub-occamablade-181717?logo=github&logoColor=white)](https://github.com/occamablade)