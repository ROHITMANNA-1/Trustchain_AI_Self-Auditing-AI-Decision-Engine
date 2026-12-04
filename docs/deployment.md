# TrustChain AI — Deployment Guide

## Target Production Architecture
- **Frontend:** Vercel (React + Vite static build)
- **Backend:** Render / Railway / Fly.io (FastAPI + Uvicorn)
- **Database:** Managed MySQL 8.0+ (Aiven, PlanetScale/MySQL, AWS RDS, or Railway MySQL)
- **File Storage:** Persistent volume or S3-compatible object storage

## Environment Variables
Ensure all variables in `.env.example` are configured in your hosting provider:
- `DATABASE_URL=mysql+pymysql://USER:PASSWORD@HOST:3306/trustchain_ai?charset=utf8mb4`
- `SECRET_KEY` (at least 32 random hex characters)
- `BACKEND_CORS_ORIGINS` (exact production frontend HTTPS URL)
- `VITE_API_BASE_URL` (exact production backend HTTPS URL)

## Database Migration
```bash
cd backend
alembic upgrade head
```

## Health Verification
```bash
curl https://your-backend-url/health
```
Expected response:
```json
{"status": "healthy", "database": "connected", "version": "1.0.0"}
```
