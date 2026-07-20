# Employee Performance Dashboard

FastHTML dashboard for employee or team performance events and predicted recruitment risk. It includes a reusable SQLite query API, a Python package, unit tests, and two Matplotlib visualizations.

## Run

```powershell
python -m pip install -r requirements.txt
python -m pip install -e python-package
python -m pytest
python report/dashboard.py
```

The package queries `employee_events.db`; the dashboard displays cumulative performance events, predicted risk, and notes.
