# ProcNanny — Automatic Process Priority Adjuster Based on CPU Usage

ProcNanny is a process monitoring and priority management system that monitors CPU usage and provides a live dashboard for viewing processes, CPU statistics, monitoring activity, and priority decisions.

It uses a **FastAPI backend** and **React dashboard** to monitor running processes and can automatically adjust the priority of eligible processes when they maintain high CPU usage for a configured period.

The system also records monitoring and priority events in JSONL logs for later analysis.

## Features

- Real-time process CPU monitoring
- Live process snapshots
- FastAPI backend
- React + Vite dashboard
- Automatic CPU-based priority management
- Configurable CPU thresholds
- Configurable monitoring interval
- Sustained high-CPU detection
- Priority recovery after CPU usage decreases
- Dry-run mode for safely testing priority decisions
- Manual process priority adjustment
- Priority action and evaluation logs
- YAML-based configuration
- Windows and Linux priority management
- Process identity verification to protect against PID reuse
- Excluded-process support
- REST API with automatically generated documentation

## How It Works

ProcNanny continuously monitors running processes and calculates their CPU usage.

When a process remains above the configured high-CPU threshold for the required duration, the priority policy can propose or apply a priority reduction.

When the process later remains below the configured low-CPU threshold for the required recovery duration, the system can restore its previous priority.

The basic flow is:

```text
Process Monitoring
       │
       ▼
CPU Usage Measurement
       │
       ▼
Rolling CPU Average
       │
       ▼
Threshold Evaluation
       │
       ├── High CPU for required duration
       │          │
       │          ▼
       │   Priority Reduction
       │
       └── Low CPU for required duration
                  │
                  ▼
          Priority Restoration
```

A cooldown period prevents the system from repeatedly changing a process priority on every monitoring cycle.

## Project Architecture

```text
ProcNanny/
│
├── procnanny/
│   ├── api.py
│   ├── logger.py
│   └── ...
│
├── frontend/
│   ├── React dashboard
│   ├── Vite configuration
│   └── ...
│
├── tests/
│   ├── unit tests
│   └── priority demonstrations
│
├── config.yaml
├── requirements.txt
├── package-lock.json
├── cpu_test.py
├── .gitignore
└── README.md
```

## Requirements

### Backend

- Python 3.11 or newer
- pip
- Windows or Linux

### Frontend

- Node.js 20.19+ or 22.12+
- npm

The Python dependencies include:

- `psutil`
- `PyYAML`
- `fastapi`
- `uvicorn`
- `httpx`

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/preetham9817/Automatic_Process_Priority_Adjuster_Based_on_CPU_Usage.git
cd Automatic_Process_Priority_Adjuster_Based_on_CPU_Usage
```

### 2. Create a Python virtual environment

#### Windows

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

#### Linux/macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Python dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Install frontend dependencies

```bash
cd frontend
npm install
cd ..
```

## Running the Application

### Start the Backend

From the project root:

```bash
python -m uvicorn procnanny.api:app --host 127.0.0.1 --port 8000
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

FastAPI documentation is available at:

```text
http://127.0.0.1:8000/docs
```

### Start the Frontend

Open another terminal:

```bash
cd frontend
npm run dev
```

The dashboard is normally available at:

```text
http://localhost:5173
```

The dashboard displays live backend status, process information, monitoring activity, priority decisions, and logs.

## Configuration

ProcNanny uses `config.yaml` to control CPU monitoring and priority management.

Example:

```yaml
cpu:
  high_threshold_percent: 60.0
  low_threshold_percent: 10.0

monitoring:
  poll_interval_seconds: 5.0
  history_window_seconds: 30.0
  excluded_processes:
    - System
    - Idle

nice:
  min_value: -20
  max_value: 19

priority_adjustment:
  enabled: true
  dry_run: false
  cooldown_seconds: 30.0
  high_duration_seconds: 15.0
  recovery_duration_seconds: 15.0
  step: 1
```

The configuration allows you to control:

- High CPU threshold
- Low CPU threshold
- Monitoring interval
- CPU history window
- Excluded processes
- Priority adjustment
- Dry-run mode
- Cooldown period
- High CPU duration
- Recovery duration
- Priority adjustment step

## Priority Management

ProcNanny supports different priority mechanisms depending on the operating system.

### Windows

Windows uses process priority classes such as:

```text
Idle
Below Normal
Normal
Above Normal
High
```

### Linux

Linux uses Unix nice values ranging from:

```text
-20 to 19
```

The application identifies the operating-system-specific priority scheme instead of treating Windows priority classes as Unix nice values.

## Dry-Run Mode

Dry-run mode allows priority decisions to be tested without actually changing the operating-system process priority.

This is useful for testing the monitoring and policy logic safely.

For example:

```yaml
priority_adjustment:
  enabled: true
  dry_run: true
```

In dry-run mode, ProcNanny records the proposed priority actions but does not call the operating-system priority setter.

## Priority Adjustment Logic

A process must remain above the configured high CPU threshold for the configured duration before a priority reduction is proposed.

Similarly, the process must remain below the low CPU threshold for the recovery duration before a priority restoration is proposed.

Conceptually:

```text
CPU >= High Threshold
        │
        ▼
High CPU Duration Reached
        │
        ▼
Priority Demotion
        │
        ▼
CPU <= Low Threshold
        │
        ▼
Recovery Duration Reached
        │
        ▼
Priority Restoration
```

CPU values between the two thresholds reset the sustained high/low timers.

A cooldown period prevents repeated priority changes from occurring on every monitoring cycle.

## Safety Features

ProcNanny includes several protections around priority changes:

- Excluded processes are not adjusted.
- Critical system processes are protected.
- Process creation time is rechecked before changing priority.
- PID reuse is guarded against.
- Priority changes are read back after an OS operation.
- Permission failures are reported as failed actions.
- Dry-run mode is available for testing.
- No root/admin privilege elevation is automatically requested.
- The API is configured to bind to loopback by default.

The backend does not provide user authentication, so it should remain bound to `127.0.0.1` and should not be exposed to an untrusted network.

## Dashboard

The React dashboard provides several sections for monitoring the system.

### Process Monitoring

Displays current process information and CPU usage.

### Priority Management

Shows current priority evaluations and policy decisions.

### Priority Logs

Displays recorded priority actions and their results.

### Settings

Allows validated monitoring and priority-management settings to be modified through the dashboard.

Changes made through the Settings page are persisted to `config.yaml` and applied by the monitoring loop on its next cycle.

## API Endpoints

Some of the main API endpoints are:

```text
GET  /api/status
GET  /api/settings
PUT  /api/settings
GET  /api/processes
GET  /api/logs
GET  /api/priority/actions
GET  /api/priority/evaluations
POST /api/monitor/start
POST /api/monitor/stop
POST /api/processes/{pid}/priority
```

FastAPI's interactive API documentation can be accessed at:

```text
http://127.0.0.1:8000/docs
```

## Logging

ProcNanny records monitoring and priority events in JSONL format.

The log can contain information such as:

- Timestamp
- Process ID
- Process name
- CPU usage
- Priority values
- Priority scheme
- Action
- Status
- Reason
- Error information

The `PROCNANNY_LOG_PATH` environment variable can be used to change the JSONL log location.

## Testing

Run the Python unit tests from the project root:

```bash
python -m unittest discover -s tests -v
```

Ruff can also be used for code checking:

```bash
ruff check procnanny tests
```

For the frontend:

```bash
cd frontend
npm test
npm run build
```

## CPU Test

The repository also contains a CPU workload test that performs CPU-intensive calculations for a limited period:

```python
import time

end = time.time() + 180

while time.time() < end:
    sum(i * i for i in range(100000))
```

This can be used as a workload for observing ProcNanny's CPU monitoring behavior.

## Example Workflow

A typical usage flow is:

```text
1. Start FastAPI backend
          ↓
2. Start React dashboard
          ↓
3. Start monitoring
          ↓
4. ProcNanny collects process CPU usage
          ↓
5. CPU usage is evaluated against thresholds
          ↓
6. Sustained high CPU is detected
          ↓
7. Priority action is proposed/applied
          ↓
8. Action is recorded in priority logs
          ↓
9. CPU usage decreases
          ↓
10. Recovery condition is satisfied
          ↓
11. Original priority is restored
```

## Security and Safety Notes

The API does not implement user authentication. Keep the backend bound to:

```text
127.0.0.1
```

and do not expose it directly to an untrusted network.

When testing live priority adjustment, use an ordinary disposable process and verify the resulting priority through the dashboard and operating-system tools.

## Future Improvements

Possible future improvements include:

- User authentication
- Remote monitoring support
- More detailed CPU and memory analytics
- Additional resource-based policies
- Improved dashboard visualizations
- Notification support
- More operating-system-specific controls
- Extended automated testing


