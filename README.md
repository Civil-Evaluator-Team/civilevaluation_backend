
# Civil Evaluator Backend

Backend API for a Nepal-focused Civil Property Evaluation System.

## Project Status

Currently under development.

## Technology Stack

- Python
- FastAPI
- Uvicorn
- SQLAlchemy
- Alembic
- Pydantic
- PostgreSQL (planned)

## Project Structure

```text
civilevaluation_backend/
├── config/
├── database/
├── models/
├── routes/
├── server/
├── services/
├── tests/
├── utils/
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── LICENSE
```

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd civilevaluation_backend
```

### 2. Create a virtual environment

Mac/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the backend

```bash
uvicorn main:app --reload
```

## API Documentation

When the server is running, visit:

http://127.0.0.1:8000/docs

## Contributors

- Ritul
- Ayush

## License

See the LICENSE file.
