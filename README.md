# TotalImport

[![CI](https://github.com/lavecchiarocco/Calculadora-Impuestos/actions/workflows/ci.yml/badge.svg)](https://github.com/lavecchiarocco/Calculadora-Impuestos/actions/workflows/ci.yml)

Calculadora de impuestos para importar a Argentina. Compara pequeños envíos, courier comercial y régimen general.

**Demo:** https://calculadora-impuestos.vercel.app

- `backend/`: API en FastAPI (Render)
- `frontend/`: React + TypeScript + Vite (Vercel)

## Correrlo en tu máquina

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

```bash
cd frontend
npm ci
VITE_API_BASE=http://localhost:8000 npm run dev
```

## Checks

En cada push a `main` y en cada PR, GitHub Actions corre `ruff` y `pytest` en el backend, y lint, tipos y build en el frontend.

> Los resultados son estimaciones orientativas, no asesoramiento profesional.
