# Fleet Management Simulator

[![Tests](https://github.com/Ykpern/fleet-management/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/fleet-management/actions/workflows/tests.yml)

Assigning the closest available unit is a simple dispatch strategy, but availability needs to be tracked explicitly to avoid double booking. This repository explores that lifecycle using Cartesian positions.

## How it works

The fleet model stores vehicle locations and availability and responds to assignment and release requests. The independent optimizer reserves one eligible vehicle per request, picks the smallest geometric distance and totals the unoccupied approach distance.

### Assignment and release events

The dispatcher updates model availability on a release; a request is assigned only if a free vehicle exists.

```mermaid
flowchart TD
    A["Vehicle coordinates and availability"] --> B{"Next dispatch event?"}
    B -->|No| L["Report assignments, occupied set and distance"]
    B -->|Yes| C{"Event type"}
    C -->|Release| D["Validate vehicle and update its position"]
    D --> E["Remove reservation"]
    E --> B
    C -->|Assign| F["Find unreserved vehicles"]
    F --> G{"Any available candidates?"}
    G -->|No| H["Record unassigned request"]
    H --> B
    G -->|Yes| I["Choose minimum geometric distance"]
    I --> J["Reserve vehicle for request"]
    J --> K["Add approach distance and record assignment"]
    K --> B
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/fleet-management.git
cd fleet-management
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`vehicles` maps names to two-dimensional coordinates; `events` contains assignment destinations and released vehicle positions.

| Field | Shape in the fixture |
| --- | --- |
| `vehicles` | object (2 keys) |
| `events` | array (5 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "vehicles": {
    "v1": [
      0,
      0
    ],
    "v2": [
      5,
      5
    ]
  },
  "events": [
    {
      "action": "assign",
      "request": "a",
      "destination": [
        4,
        4
      ]
    },
    {
      "action": "assign",
      "request": "b",
      "destination": [
        0,
        0
      ]
    },
    {
      "action": "assign",
      "request": "c",
      "destination": [
        1,
        1
      ]
    },
    {
      "action": "release",
      "vehicle": "v2",
      "position": [
        2,
        2
      ]
    },
    {
      "action": "assign",
      "request": "d",
      "destination": [
        2,
        3
      ]
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `unassigned` | Unallocated requests | `1` |
| `engineering_analysis.occupied` | Vehicles currently reserved | `["v1", "v2"]` |
| `engineering_analysis.total_deadhead_distance` | Sum of geometric approach distances | `2.4142` |

The `engineering_analysis` section comes from `dispatch_optimizer.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Assign more requests than available vehicles, then release one and inspect which request can be assigned.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`dispatch_fleet.py`](dispatch_fleet.py) | Replay availability and assignment. |
| [`dispatch_session.py`](dispatch_session.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`dispatch_optimizer.py`](dispatch_optimizer.py) | Choose nearest free vehicle. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `dispatch_optimizer.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_dispatch_optimizer.py`](test_dispatch_optimizer.py) pins the following sample expectations (excerpt):

```python
self.assertIsNone(report['assignments'][2]['vehicle'])
self.assertEqual(report['assignments'][0]['vehicle'], 'v2')
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_dispatch_fleet.py
python test_dispatch_session.py
python test_server.py
python test_dispatch_optimizer.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

There is no road network, traffic estimation, capacity constraint or real fleet integration.
