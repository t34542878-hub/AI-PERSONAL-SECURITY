# AI Personal Security — Production Deployment Guide (Render + Vercel)

## 1. Backend Deployment — Render (FastAPI)

1. Sign in to [Render](https://render.com) and click **New → Blueprint** (or **New → Web Service**).
2. Connect the GitHub repository: `https://github.com/t34542878-hub/AI-PERSONAL-SECURITY`.
3. Render automatically detects `render.yaml`:
   - **Root Directory:** `backend`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Health Check:** `/api/v1/system/health`
4. Set these environment variables in the Render dashboard (never commit them to GitHub):
   - `CORS_ORIGINS` → your deployed Vercel URL (e.g., `https://your-app.vercel.app`)
   - `GEMINI_API_KEY`
   - `OPENAI_API_KEY`
   - `ANTHROPIC_API_KEY`
   - `VIRUSTOTAL_API_KEY`
   - `GOOGLE_SAFE_BROWSING_API_KEY`
5. After deployment, note your public backend URL (e.g., `https://ai-personal-security-api.onrender.com`).
   - Health check: `GET /api/v1/system/health`
   - API docs: `GET /docs`
   - Integrations status: `GET /api/integrations/status`

## 2. Frontend Deployment — Vercel (Next.js)

1. Sign in to [Vercel](https://vercel.com) and click **Add New → Project**.
2. Import `t34542878-hub/AI-PERSONAL-SECURITY`.
3. Set **Root Directory** to `frontend`.
4. Add environment variable:
   - `NEXT_PUBLIC_API_URL` → your deployed Render backend URL (e.g., `https://ai-personal-security-api.onrender.com`)
5. Click **Deploy**.
6. Copy the generated Vercel HTTPS URL and paste it into `CORS_ORIGINS` on Render, then trigger a redeploy of the Render service.

## 3. Security Checklist

- `backend/.env` and `frontend/.env.local` are excluded by `.gitignore`.
- All 5 external AI and threat intelligence API keys live strictly on the Render backend.
- The frontend never receives or stores secret API keys.
