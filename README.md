# Credit Card Fraud Detection

A working academic project for analysing transaction risk, reviewing suspicious activity, and understanding a trained machine-learning model. It combines a React dashboard, a Python API, PostgreSQL, and a separate Python model service.

[Public dashboard](https://credit-card-fraud-console.onrender.com/)

The public dashboard uses the real Python API, a Neon PostgreSQL database, and the trained model service. **Whole-app mock mode is off.** Accounts and review decisions are saved in the database. A separate, clearly labelled **mock checkout** lets you demonstrate successful, declined and cancelled payment attempts without a payment-provider account or real money. Razorpay remains disabled until the payment integration owner activates it.

| Published service | Address |
| --- | --- |
| Website | [Open the dashboard](https://credit-card-fraud-console.onrender.com/) |
| API health | [Check PostgreSQL connectivity](https://credit-card-fraud-api-lacc.onrender.com/health) |
| Model health | [Check the trained model](https://credit-card-fraud-detection-75bx.onrender.com/health) |

New accounts start with no transactions. Register, save your recovery codes, and use **Simulate** to analyse historical dataset samples or **Batch AI analysis** to analyse a compatible CSV. The simulation label describes where the transactions came from; their scores are produced by the trained model. Free hosting can take time to start after inactivity.

## Features

- Registration, login, protected routes, and editing your own name/email.
- One-time recovery codes, password changes, and revocable login sessions.
- Dashboard totals, flagged share, average score, activity chart, and histogram.
- Latest transactions refreshed every five seconds; alerts every 15 seconds.
- Flagged transactions with date/risk filters, pagination, and manual decisions.
- Historical simulation using genuine dataset rows and the trained model.
- CSV batch analysis of up to 100 compatible rows, with XGBoost, Random Forest, or their fixed 50:50 combination, plus short threshold-based explanations.
- Browser-local screenshot text recognition in English/Hindi, editable extracted details and a verification checklist.
- Model version, threshold and evaluation metrics available in the model API and saved reports; the internal performance card is kept off the main dashboard.
- English/Hindi, light/dark mode, four themes, font choices and text sizes.
- Full-width desktop layout and responsive phone navigation.
- PostgreSQL persistence, migrations, user scoping, review audits and payment uniqueness.
- Razorpay server-created orders, signature verification and retry-safe payment notifications.
- A provider-free mock checkout with saved simulated transactions, failed/cancelled outcomes and duplicate protection.
- A separate payment-scoring pipeline, an honest readiness card, and manual rescoring after a compatible payment model is trained.

## Screenshots

### Dashboard

![Desktop dashboard](docs/screenshots/dashboard-desktop.png)

### Flagged transactions

![Flagged transaction review](docs/screenshots/flagged-desktop.png)

### Phone layout

![Phone dashboard](docs/screenshots/dashboard-mobile.png)

### Hindi and dark mode

![Hindi appearance settings](docs/screenshots/appearance-dark-hindi.png)

Screenshots show the interface; transaction data depends on the selected mode.

## Architecture

```text
React dashboard -> Python FastAPI API -> PostgreSQL
                            |-> Python model service
                            |-> Razorpay, when enabled
```

| Folder | Purpose |
| --- | --- |
| client/ | React, Vite, Tailwind, Axios, Recharts, optional mock adapter |
| server/ | Active FastAPI API, SQLAlchemy/PostgreSQL, JWT and Razorpay |
| server/migrations/ | Versioned database migrations |
| server/scripts/ | Schema setup and optional MongoDB import |
| scripts/verify_deployment.py | Read-only checks of the published frontend, API and model |
| ml-service/ | Model, prediction API, training and evaluation |
| docs/API_CONTRACT.md | Exact API routes and JSON shapes |
| render.yaml | Three-service Render deployment configuration |

The old Express implementation remains in server/legacy-express/ for reference. Do not deploy it.

For a guided tour of the folders and a transaction's path through the application, see [the code guide](docs/CODE_GUIDE.md).

## What the AI results mean

The historical models use the ULB/Kaggle dataset: Time, V1–V28, and Amount. Training splits data before fitting/resampling, compares logistic regression, XGBoost and Random Forest, selects the threshold using validation data, and evaluates on a held-out test split. Isolation Forest is a research baseline.

The saved XGBoost model's held-out results are precision **0.8300**, recall **0.8384**, F1 **0.8342**, ROC-AUC **0.9700**, and PR-AUC **0.8652**. Its confusion matrix is `[[56846, 17], [16, 83]]` and threshold is about **0.0795**. These describe historical data, not current merchant payment performance. See [the model guide](ml-service/README.md).

Random Forest is also trained on the same historical split and can be selected in **Batch AI analysis**. Its held-out precision is **0.8617**, recall **0.8182**, F1 **0.8394**, and PR-AUC **0.8553**. XGBoost remains the default: it scored batches faster and had better recall and PR-AUC in this comparison. Batch predictions are vectorized; loading Random Forest is deferred until it is requested. These are measured tradeoffs, not a claim that combining models automatically improves accuracy. See [the comparison and reproduction guide](docs/RANDOM_FOREST.md).

The optional **combined** batch choice averages the two probabilities equally. It shows each model's score, its own decision threshold, and whether their flags agree. Its recorded test F1 is **0.8351** and PR-AUC is **0.8629**; it did not beat XGBoost's validation PR-AUC and does not replace the default. The feature reuses the existing trained artifacts and archived evaluation without retraining or changing them. A short reason explains a threshold decision; it does not prove fraud. Both models must be available for a combined result.

Razorpay does not provide the dataset's anonymous PCA features. A separate pipeline uses only verified payment amount, currency, method and timestamp, with account scoping. Captured payments are saved before a bounded scoring attempt. **This payment model is untrained** because no labelled merchant payment data has been supplied. Until a compatible, validated model is explicitly enabled, payments retain **null probability** and **UNSCORED / pending review**, with a clear reason. They receive no invented sample score. Manual review records a person's decision; it does not stop or reverse a captured payment.

Simulation uses labelled historical samples and remains marked simulated. Batch analysis does not persist uploaded rows. The payment pipeline includes chronological training/evaluation, data and quality checks, model expiry, account checks and a guarded activation path. Training data and payment model artifacts stay private. Once trained and activated, **Retry payment AI** can score compatible saved payments without erasing human review decisions. Historical model scores and metrics never substitute for this separate payment model.

## Screenshot review

Open **Screenshot review**, choose a PNG, JPEG or WebP image up to 5 MB, and select English or English + Hindi. The browser reads the text with Tesseract OCR. Check and correct the extracted text before reviewing the amount, recipient, reference and status shown on the receipt.

This tool highlights text that needs checking, such as conflicting statuses, unclear amounts or a future date, and supplies verification steps. **Every result says “Needs verification,” including screenshots with no obvious warning signs.** A screenshot can be edited; only the bank or payment provider can confirm the actual payment. The tool never assigns a screenshot fraud probability or invents the historical models' missing V1–V28 inputs.

Images and extracted text stay in the current browser page; they are not uploaded to the API or saved to an account. OCR software and language files are downloaded from the website as needed. Clear the page or leave it to release the image and text. Avoid screenshots containing passwords, PINs, OTPs or sensitive customer information. See [data handling](PRIVACY.md).

## Run locally with real storage

Use Node.js 22, Python 3.12 and PostgreSQL 17 or later.

1. Create a PostgreSQL database. Copy server/.env.example to server/.env. Fill DATABASE_URL, a random JWT_SECRET of at least 32 characters, CLIENT_URL=http://localhost:5173, ML_SERVICE_URL=http://localhost:8000, and ML_API_KEY. Keep payment flags false.
2. In a terminal inside ml-service/, run:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip==26.2
python -m pip install -r requirements.txt
$env:ML_API_KEY = '<the same key used by the API>'
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

3. In another terminal inside server/, run:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip==26.2
python -m pip install -r requirements.txt
python scripts/migrate_database.py
uvicorn app.main:app --host 127.0.0.1 --port 5000
```

4. In a terminal inside client/, run:

```powershell
npm ci
Copy-Item .env.example .env
npm run dev
```

The client example uses VITE_API_URL=http://localhost:5000 and VITE_USE_MOCK=false. Open http://localhost:5173, register, and use Simulate or Batch AI analysis. New databases start empty. Both Python /health endpoints should succeed first.

Alternatively, [Docker Compose](docker-compose.yml) runs PostgreSQL, API and ML locally; run the client separately. Set its required secrets before `docker compose up --build`. Docker execution has not been verified on the Windows development machine.

## Deploy

Follow [the deployment guide](docs/DEPLOYMENT.md):

**PostgreSQL -> ML service -> Python API -> React static site -> smoke tests.**

The Render Blueprint supplies real-mode frontend settings, health checks, migrations and a shared ML key. You supply the database connection and public URLs. It creates no paid database and enables no real payments. Free services sleep when idle and are suitable for a demonstration, not an availability guarantee for real-money operations.

Build-time VITE_ variables are public. Keep database passwords, JWT secrets, Razorpay secrets and the ML key exclusively on backend services. Rebuild the frontend after API URL/mock setting changes.

For existing MongoDB records, follow the preview-first [PostgreSQL migration and backup guide](docs/POSTGRESQL.md). It never deletes the source. Old payment sample scores are explicitly cleared during import; preserve an original backup.

## Razorpay

For a classroom presentation, set `MOCK_CHECKOUT_ENABLED=true` on the Python API and leave `PAYMENTS_ENABLED=false`, `ALLOW_LIVE_PAYMENTS=false` and frontend `VITE_USE_MOCK=false`. The dashboard's **Try test payment** button opens the local mock payment screen. A successful attempt saves one PostgreSQL transaction labelled **Test payment**; declined or cancelled attempts save no transaction. Repeating completion of the same order does not create a duplicate. No card, UPI, bank or provider credentials are needed or collected. The checkout states that no money is charged.

Mock checkout transactions remain `UNSCORED` with a null probability and a clear mock-payment reason. They have no valid model input features and never train or activate the real-payment model. Use **Simulate** or **Batch AI analysis** separately to demonstrate the trained historical models. The payment mock is independent of the whole-app in-memory mock adapter.

Razorpay payments start disabled. When test credentials are available, add them only on the API, set PAYMENTS_ENABLED=true and keep ALLOW_LIVE_PAYMENTS=false. Configure the payment.captured webhook at `<API URL>/api/webhooks/razorpay` with a matching secret. Test mode moves no real money.

Set `MOCK_CHECKOUT_ENABLED=false` before enabling Razorpay. While the mock flag is true, new checkout sessions always use the mock provider, even if real provider credentials are present.

Live payments require Razorpay approval, live credentials, deliberate activation, operational testing and appropriate policies. Automatic refunds/disputes and live fraud prevention are outside this release.

The [payment handoff](docs/PAYMENT_HANDOFF.md) gives the integration owner the exact settings, callback URL and acceptance checks. Publishing the rest of the application does not require payment activation.

## Account recovery

Registration displays a set of recovery codes once. Save them in a password manager or another private place. A code and the account's sign-in email let you set a new password from **Forgot password?** Each code can be used only once; the server stores hashes, not the original codes.

In **My profile**, you can change your password, replace the recovery-code set, or sign out all sessions. Changing the sign-in email requires your current password. Password recovery and password changes invalidate previous login sessions. Existing accounts can generate their first code set from the profile page.

There is no email-sending service or email verification in this deployment. Email is a sign-in identifier, not a verified identity. If both the password and all recovery codes are lost, there is no automatic recovery route. Never put codes or passwords in GitHub issues. See [security guidance](SECURITY.md) and [data handling](PRIVACY.md).

## Mock mode and preferences

Set VITE_USE_MOCK=true only for a frontend demonstration. Mock responses need no database/model/provider. Example scores are fictional; demo checkout processes no payment. Real builds omit the mock implementation.

Appearance/language settings are browser-local. Mock profiles are browser-local; real profiles are in PostgreSQL. Mock and real tokens use separate storage keys, so switching modes requires signing in again. Transactions/reviews survive restarts only through the real API/database.

## Verification

See [testing instructions](docs/TESTING.md). CI checks the frontend, API against PostgreSQL, and ML service on pushes and pull requests. Tests exercise the saved model, migrations, account isolation, reviews and mocked Razorpay verification/retries. They never make an actual charge.

From the repository root, run `python scripts/verify_deployment.py` for public health, CORS, authentication-boundary and frontend-route checks. The same check runs daily at 07:17 UTC (12:47 IST) in GitHub Actions and is available as **Check published website → Run workflow**. It uses no secrets and creates no account or payment. Scheduled runs can be delayed or disabled by GitHub; this is a daily check, not an uptime guarantee. See [free operations and encrypted backups](docs/FREE_OPERATIONS.md) for recovery and notification setup. Authenticated browser flows and database recovery still need the checks described in the testing and operations guides.
