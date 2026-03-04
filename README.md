# Nano Banana Furniture Image Optimizer (Local AI App)

Local full-stack AI application for generating professional furniture catalog images in **single** and **batch** mode.

## Quick Start Scripts

All startup scripts are in `startup_scripts/`. Run from that folder in two terminals (one backend, one frontend).

Or run both with a single command using `start_all` scripts.

### macOS/Linux

```bash
cd startup_scripts
chmod +x start_backend.sh start_frontend.sh
./start_backend.sh
./start_frontend.sh
```

Single command:

```bash
cd startup_scripts
chmod +x start_all.sh
./start_all.sh
```

### Windows (PowerShell)

```powershell
cd startup_scripts
.\start_backend.ps1
.\start_frontend.ps1
```

Single command:

```powershell
cd startup_scripts
.\start_all.ps1
```

### Windows (cmd)

```bat
cd startup_scripts
start_backend.bat
start_frontend.bat
```

Single command:

```bat
cd startup_scripts
start_all.bat
```

### Windows (Git Bash)

```bash
cd startup_scripts
./start_backend.sh
./start_frontend.sh
```

Single command:

```bash
cd startup_scripts
chmod +x start_all.sh
./start_all.sh
```

If you use Git Bash, do not run `source .venv/bin/activate` on Windows. Use `source .venv/Scripts/activate`.

## Docker Compose

From project root:

```bash
docker compose up --build
```

### macOS Docker build steps

1. Install and open Docker Desktop for Mac.
2. Verify Docker is running:

```bash
docker --version
docker compose version
```

3. Build images:

```bash
docker compose build
```

4. Start containers:

```bash
docker compose up
```

Run in detached mode (optional):

```bash
docker compose up -d
```

View logs (optional):

```bash
docker compose logs -f
```

Services:

- Frontend: `http://localhost:5174`
- Backend: `http://localhost:8000`

Stop:

```bash
docker compose down
```

## Stack

- Frontend: React + Vite + TypeScript + TailwindCSS
- Backend: FastAPI (Python)
- AI connectors: Gemini Image API + Nano Banana API

## Project Structure

- `frontend/`
- `backend/`
  - `app/main.py`
  - `routes/`
  - `services/`
  - `core/`
  - `config/models.yaml`
  - `config/prompt_templates.yaml`
- `generated/`
  - `uploaded/` (uploaded source furniture images)
  - `outputs/<product>/` (generated images grouped by product)

## Backend Setup (macOS/Linux/Windows)

### macOS/Linux

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Windows (PowerShell)

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If script execution is blocked in PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### Windows (cmd)

```bat
cd backend
py -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
```

### Windows (Git Bash)

```bash
cd backend
py -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
```

Important: In Git Bash on Windows, `source .venv/bin/activate` does not work because the venv scripts are under `Scripts/`, not `bin/`.

From project root create env file:

```bash
cp .env.example .env
```

Windows alternative:

```bat
copy .env.example .env
```

Edit `.env` with your keys and endpoints.

Run backend:

### macOS/Linux

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Windows (PowerShell/cmd)

```bat
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Windows (Git Bash)

```bash
cd backend
source .venv/Scripts/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Note: Backend auto-loads `.env` from project root, so no OS-specific export command is required.

## Frontend Setup (macOS/Linux/Windows)

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Windows alternative for env file:

```bat
cd frontend
copy .env.example .env
npm install
npm run dev
```

Windows (Git Bash) works with the same frontend commands:

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

## Quick Troubleshooting

- `source .venv/bin/activate` fails on Windows: use `source .venv/Scripts/activate` (Git Bash) or `.\.venv\Scripts\Activate.ps1` (PowerShell).
- `uvicorn: command not found`: run `python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`.
- `py` not found: install Python from python.org and ensure launcher is enabled, or use `python` instead of `py`.

Frontend runs at `http://localhost:5173` and connects to backend at `http://localhost:8000`.

## Implemented API Endpoints

- `POST /upload`
- `POST /upload/batch`
- `POST /generate`
- `POST /generate-async`
- `POST /generate-batch`
- `POST /generate-batch-async`
- `GET /jobs`
- `GET /jobs/{job_id}`
- `GET /usage/events`
- `GET /usage/summary`
- `GET /models`
- `GET /prompt-templates`
- `POST /prompt-templates` (save custom templates)

Async endpoints support browser-refresh resume flow via job polling.

## Prompt Engineering System

Prompt sections are editable and structured as:

- ROLE
- PRODUCT_LOCK
- IMAGE_REQUIREMENTS
- POSITIVE_PROMPTS
- NEGATIVE_PROMPTS
- OUTPUT_FORMAT

Backend combines sections in `backend/core/prompt_builder.py`.

## Model Configuration

Add new models in `backend/config/models.yaml` and implement corresponding service in `backend/services/`.

You can track estimated API cost by model with pricing fields in `models.yaml`:

- `cost_per_api_call_usd`
- `cost_per_image_usd`

Usage logs are written to `generated/usage/events.jsonl`.

Auth mode is configurable per model:

- `auth_mode: google_api_key` → sends `x-goog-api-key` and `?key=` (recommended for Google Gemini-style endpoints)
- `auth_mode: bearer` → sends `Authorization: Bearer <token>`

## Expected Provider Response

`GeminiService` and `NanoBananaService` expect provider JSON:

```json
{
  "images": ["<base64_png>", "<base64_png>"]
}
```

If your provider schema differs, only update:

- `backend/services/gemini_service.py`
- `backend/services/nano_banana_service.py`

## Workflow

### Single Mode

1. Upload one furniture image
2. Select model
3. Select or edit prompt template
4. Generate exactly 6 images
5. Download images from gallery

### Batch Mode

1. Upload multiple furniture images
2. Select model
3. Select or edit prompt template
4. Generate all products sequentially
5. Download generated results
