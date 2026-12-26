# Fleet Management Simulator

Assigning the closest available unit is a simple dispatch strategy, but availability needs to be tracked explicitly to avoid double booking. This repository explores that lifecycle using Cartesian positions.

[![Tests](https://github.com/Ykpern/fleet-management/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/fleet-management/actions/workflows/tests.yml)

## Start with a reproducible request

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/fleet-management.git
cd fleet-management
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Availability changes the candidate set

The fleet model stores vehicle locations and availability and responds to assignment and release requests. The independent optimizer reserves one eligible vehicle per request, picks the smallest geometric distance and totals the unoccupied approach distance.

Choosing the nearest vehicle is conditional on it being free at that event. Reservation and release alter future decisions; geometric distance is only a proxy for real travel time.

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

## Two vehicles become occupied

The fixture begins with distinct coordinates for `v1` and `v2`. Greedy assignment reserves both available vehicles, leaving a later request unassigned. The approach-distance total in the independent replay is about 2.4142 coordinate units.

`vehicles` maps names to two-dimensional coordinates; `events` contains assignment destinations and released vehicle positions.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `vehicles`: object (2 keys); `events`: array (5 items; object).

- Unallocated requests: `1` (`unassigned`)
- Vehicles currently reserved: `["v1", "v2"]` (`engineering_analysis.occupied`)
- Sum of geometric approach distances: `2.4142` (`engineering_analysis.total_deadhead_distance`)

## Local service and batch requests

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

## Regression and integration checks

[`test_dispatch_optimizer.py`](test_dispatch_optimizer.py) checks the sample invariants, including:

```python
self.assertIsNone(report['assignments'][2]['vehicle'])
self.assertEqual(report['assignments'][0]['vehicle'], 'v2')
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_dispatch_fleet.py
python test_dispatch_session.py
python test_server.py
python test_dispatch_optimizer.py
python test_client.py
python test_batch_runner.py
```

## Implementation entry points

- [`dispatch_fleet.py`](dispatch_fleet.py) — Replay availability and assignment. Code: `Fleet`.
- [`dispatch_session.py`](dispatch_session.py) — Dispatch and reservation report (scenario orchestration). Code: `base_run`, `run`.
- [`dispatch_optimizer.py`](dispatch_optimizer.py) — Choose nearest free vehicle. Code: `analyze`.

## Exercise another request sequence

Assign more requests than available vehicles, then release one and inspect which request can be assigned.

## Deployment boundaries

There is no road network, traffic estimation, capacity constraint or real fleet integration.
