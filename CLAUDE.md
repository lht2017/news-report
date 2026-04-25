# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

财经快讯 (Financial News Flash) — a real-time financial news aggregation and push platform for A-stock investors. Two separate codebases in one repo:

- **Frontend:** Next.js 14 (App Router) + React 18 + TypeScript + Tailwind CSS v4
- **Backend:** Python 3.11 + FastAPI

## Commands

### Frontend (run from repo root)
```
npm run dev        # Dev server on port 3000
npm run build      # Production build
npm run start      # Production server
npm run lint       # ESLint
```

### Backend (run from `backend/`)
```
docker-compose up -d                                    # Start Postgres 15, MongoDB 7, Redis 7
uvicorn app.main:app --reload --port 8000               # Dev API server
docker-compose -f docker-compose.prod.yml up -d --build # Full production stack
```

No test runner is configured in `package.json`. Backend test instructions are in `backend/docs/`.

## Architecture

### Frontend (`src/`)

- **App Router** with `"use client"` on all interactive pages.
- **Path alias:** `@/*` → `./src/*`.
- **Layout hierarchy:** Root layout → `ThemeProvider` → `GlobalProvider` → `MainLayout` (shell with navbar, sidebar, mobile tabbar, flash news bar).
- **State management:** React Context (`GlobalProvider`) with `localStorage` persistence via `useLocalStorage` hook. No external state library.
- **API layer (`src/lib/api/`):** Currently uses **mock data** (`USE_MOCK = true` in both `news.ts` and `dm.ts`). Mock generators use `mockjs` in `src/mock/`. Real backend endpoints are defined but not wired.
- **Responsive:** `useIsMobile()` hook splits UI — PC has collapsible sidebar + flash news bar; mobile has bottom tab bar + slide-out sidebar.
- **Native wrapper:** Capacitor 6.x bridges (`src/utils/native.ts`) for StatusBar, Keyboard, SplashScreen, Share.

### Backend (`backend/app/`)

- **Layered architecture:** API routes (`api/v1/`) → services (`services/`) → data models.
- **Triple database strategy:**
  - PostgreSQL (SQLAlchemy async + asyncpg): structured data — stocks, user subscriptions, push configs
  - MongoDB (Motor): documents — news content, DM (董秘) Q&A interactions
  - Redis: caching, Redis Streams message queue, sessions
- **Spider/crawler system** (`spiders/` + `crawlers/`): Adapter pattern (currently `eastmoney` adapter). Redis Streams decouple crawling from processing.
- **NLP pipeline** (`nlp/`): jieba-based Chinese segmentation, keyword topic classification, 1–5 importance rating, sensitive word detection.
- **Push notifications** (`services/push_service.py`, `wechat_service.py`): WeChat Work bot webhooks. Jinja2/Markdown templates in `templates/push/`.
- **Scheduled tasks** (`tasks/`): APScheduler runs crawlers every minute, timed reports on trading days, cleanup jobs.

### Key Pages & Routes

| Route | Purpose |
|-------|---------|
| `/` | News feed with infinite scroll, tag/source/importance filters |
| `/news/[id]` | News article detail |
| `/dm-interaction` | Company secretary Q&A list |
| `/dm/[id]` | Individual Q&A detail |
| `/subscribe` | Subscription management |
| `/profile` | User settings and push config |

Backend API prefix: `/api/v1/` with routers for news, dm, stocks, subscribes, user.

## Key Conventions

- All backend config via Pydantic Settings with env vars (see `backend/.env.example`).
- Frontend config constants in `src/config/index.ts` (nav items, tags, sources, layout breakpoints).
- TypeScript strict mode enabled.
- Tailwind v4 with PostCSS plugin (`@tailwindcss/postcss`), not the classic `tailwind.config.js` approach.
- Backend uses `loguru` for logging, not stdlib `logging`.
