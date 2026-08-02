# Agentic AI for MSMEs — Phase 1

Predictive Inventory + Automated Customer Re-engagement, built for a home-renovation-style
retail/MSME business. Runs in **demo mode** out of the box (seeded data, no real API keys
needed) so you can present it immediately, then flip a flag to go live with real Shopify +
WhatsApp data.

## What's included

- **Module 1 — Predictive Inventory**: pulls sales history, forecasts stock depletion per SKU,
  raises reorder alerts before you run out.
- **Module 2 — Automated Customer Re-engagement**: when a product restocks, finds past buyers
  and sends them a WhatsApp message automatically.
- Modular backend architecture — future modules (accounting, compliance, digital assistant)
  can be added as new packages without touching existing code.

## Quick start (demo mode, no API keys needed)

```bash
# 1. Set up env files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# 2. Start everything
docker-compose up --build

# 3. Seed demo data (in a new terminal, once containers are up)
docker-compose exec backend python -m app.seed
```

Then open:
- Frontend dashboard: http://localhost:5173
- Backend API docs: http://localhost:8000/docs

Login with the credentials printed by the seed script (default: `owner@example.com` /
`changeme123`, or whatever you set in `backend/.env`).

## Running locally without Docker

**Backend:**
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
# use a local Postgres, or swap DATABASE_URL in .env for sqlite:///./dev.db for a quick test
python -m app.seed
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## Going live with real data

### Shopify (real inventory/sales data)
1. Create a free dev store at [partners.shopify.com](https://partners.shopify.com).
2. In the store admin: Settings → Apps and sales channels → Develop apps → create an app →
   grant `read_orders` and `read_products` scopes → install → copy the Admin API access token.
3. In `backend/.env`, set:
   ```
   DEMO_MODE=false
   SHOPIFY_SHOP_DOMAIN=your-dev-store.myshopify.com
   SHOPIFY_ADMIN_API_TOKEN=shpat_xxxxxxxx
   ```

### Twilio WhatsApp Sandbox (real WhatsApp messages)
1. Sign up free at [twilio.com](https://www.twilio.com).
2. In the console, go to Messaging → Try it out → Send a WhatsApp message, and note the sandbox
   number + join code.
3. From your own phone, send the join code to the sandbox number on WhatsApp (this "opts in"
   your number so the sandbox can message you back).
4. In `backend/.env`, set:
   ```
   DEMO_MODE=false
   TWILIO_ACCOUNT_SID=ACxxxxxxxx
   TWILIO_AUTH_TOKEN=xxxxxxxx
   TWILIO_WHATSAPP_FROM=whatsapp:+14155238886
   ```

With `DEMO_MODE=false`, the scheduled job (every 6 hours, see `app/scheduler.py`) will pull
real Shopify data, and re-engagement triggers will send real WhatsApp messages via Twilio.

## Project structure

```
backend/
  app/
    core/            → shared models (Product, Customer, SalesTransaction, PurchaseHistory)
    integrations/     → Shopify + Twilio clients (demo-mode aware)
    modules/
      inventory/       → forecasting engine, reorder alerts
      reengagement/     → customer matching, WhatsApp messaging
    main.py, auth.py, scheduler.py, seed.py
frontend/
  src/
    pages/            → Login, Dashboard (alerts), Forecasts, Reengagement
    components/       → Navbar, AlertCard, ProtectedRoute
    api.js            → API client
```

## Adding a new module later (e.g. accounting/compliance)

1. Create `backend/app/modules/<new_module>/` with `models.py`, `service.py`, `router.py`
   following the same pattern as `inventory` or `reengagement`.
2. Register the router in `app/main.py`: `app.include_router(<new_module>_router)`.
3. Import its models in `seed.py` / `main.py` so `create_all` picks them up.

No existing module code needs to change.

## Notes on the forecasting model

The demand forecast uses a lightweight velocity-based estimate (recent average daily sales vs.
current stock), not Prophet — this keeps the dependency footprint small and installs reliably.
If you want seasonal/trend-aware forecasting for your final report, swap the implementation in
`app/modules/inventory/forecasting.py`; nothing else in the module needs to change.
