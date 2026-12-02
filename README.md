# NetPulse

NetPulse is a FastAPI and SQLite device inventory with a React dashboard. This project was created from scratch because the previous NetPulse project was not present in the workspace.

## Backend

From the project root on Linux or macOS:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/seed_devices.py
python -m pytest -q
python -m uvicorn app.main:app --reload
```

On Windows, activate the environment with `.\.venv\Scripts\Activate.ps1` instead. The seed script inserts the 15 demo devices if their name or IP address is not already present; it never replaces existing records. SQLite data is stored in `netpulse.db` at the project root.

API documentation is available at http://127.0.0.1:8000/docs. `GET /devices` supports `status`, `device_type`, `search`, `limit`, and `offset`. Without pagination parameters it returns all matches. Setting `offset` without `limit` uses `DEFAULT_PAGE_SIZE` (20 unless overridden by the environment).

## Dashboard

In a second terminal:

```sh
cd frontend
npm install
npm run build
npm run dev
```

Open the Vite URL shown in the terminal. The development server proxies `/devices` to the backend on port 8000, so keep both servers running.