# 🚀 GhostCoder Deployment Guide

## Quick Deploy (Free Tier)

### Backend → Render.com

1. **Push to GitHub** (if not already)
   ```bash
   git add .
   git commit -m "Add deployment config"
   git push origin main
   ```

2. **Deploy on Render**
   - Go to [render.com](https://render.com) → New → Web Service
   - Connect your GitHub repo
   - Settings:
     - **Root Directory**: `backend`
     - **Runtime**: Python 3
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - Add Environment Variable:
     - `GROQ_API_KEY` = your Groq API key
   - Click **Create Web Service**

3. **Copy your backend URL** (e.g., `https://ghostcoder-api.onrender.com`)

---

### Frontend → Vercel

1. **Deploy on Vercel**
   - Go to [vercel.com](https://vercel.com) → New Project
   - Import your GitHub repo
   - Settings:
     - **Root Directory**: `frontend`
     - **Framework Preset**: Next.js (auto-detected)
   - Add Environment Variable:
     - `NEXT_PUBLIC_API_URL` = your Render backend URL
   - Click **Deploy**

---

## Environment Variables Summary

| Service  | Variable            | Value                              |
|----------|--------------------|------------------------------------|
| Backend  | `GROQ_API_KEY`     | Your Groq API key                  |
| Frontend | `NEXT_PUBLIC_API_URL` | Your backend URL (from Render)  |

---

## Get a Free Groq API Key

1. Go to [console.groq.com](https://console.groq.com)
2. Sign up (free)
3. Create an API key
4. Add it to your Render environment variables

---

## Test Your Deployment

```bash
# Test backend
curl https://your-backend.onrender.com/health

# Test frontend
# Visit https://your-frontend.vercel.app
```

That's it! 👻
