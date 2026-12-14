# AlertCircle — deployable starter project

AlertCircle is an emergency communication starter with a working FastAPI backend,
SQLite/PostgreSQL support, a web dashboard, contact management, SOS creation,
acknowledgements, status tracking, optional Firebase push, and optional Twilio SMS/voice.

## Important safety limits
- This is a functional starter, not a certified emergency-response service.
- Push delivery depends on Firebase configuration and recipient device registration.
- SMS/voice depend on a configured provider, verified sender, network and provider rules.
- Android/iOS cannot be forced to bypass every silent/DND/lock-screen setting.
- A provider accepting a request is not proof that a person received or noticed it.
- Do not use this as a replacement for India's 112 emergency service.

## Run locally (Windows PowerShell)
1. Install Python 3.10+.
2. Open this folder in VS Code.
3. Create a virtual environment:
   `py -m venv .venv`
   `.\.venv\Scripts\Activate.ps1`
4. Install dependencies:
   `pip install -r requirements.txt`
5. Copy `.env.example` to `.env` and set a strong `APP_SECRET`.
6. Start:
   `uvicorn app.main:app --reload`
7. Open http://127.0.0.1:8000

The first run creates the database and a development admin account from `.env`.
Change the default credentials before exposing the app to the internet.

## Docker
`docker compose up --build`

## Optional Firebase push
1. Create a Firebase project and enable Cloud Messaging.
2. Download a service-account JSON file and store it securely outside Git.
3. Set `FIREBASE_CREDENTIALS=/absolute/path/to/service-account.json`.
4. Register recipient device FCM tokens through the authenticated API.
5. Android client integration is scaffolded in `android/`; configure `google-services.json`
   and your Firebase project before building.

## Optional Twilio SMS and voice
Set `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_NUMBER`,
and `PUBLIC_BASE_URL` in `.env`. Calls and SMS incur provider charges.
Only contact users who have explicitly opted in.

## Database
SQLite is the default for local development. Set `DATABASE_URL` to a PostgreSQL URL
for deployment, for example:
`postgresql+psycopg://USER:PASSWORD@HOST:5432/DBNAME`

## Deploy
- Backend/web: deploy this repository to a Python-capable host such as Render.
- Set all environment variables from `.env.example` in the host dashboard.
- Use managed PostgreSQL for production.
- Configure HTTPS and a persistent worker/queue before production emergency use.
- Configure Firebase/Twilio separately; they are not activated by default.
- Never commit `.env`, Firebase service-account JSON, signing keys or credentials.

## API docs
After starting the server, visit `/docs`.

## Current implementation status
Working locally:
- Signup/login with JWT
- Authenticated contact CRUD
- Emergency groups
- SOS incident creation
- Per-recipient acknowledgement
- Incident status and history
- Optional Firebase push attempt
- Optional Twilio SMS/call attempt
- Basic responsive web dashboard

Not included as guaranteed behavior:
- Guaranteed loud alert over silent/DND
- Carrier/government Wireless Emergency Alerts
- Guaranteed SMS/call delivery
- Background location tracking
- Certified emergency dispatch
