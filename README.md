# Credit Card Fraud Detection

This dashboard helps a reviewer decide which card transactions to investigate. Upload historical card data to compare two fraud models, or open a payment receipt to find the amount, status and reference to check in the receiving bank account.

[Open the dashboard](https://credit-card-fraud-console.onrender.com/) · [Try the sample files](examples/README.md) · [Run locally](#run-locally) · [Browse the documentation](docs/README.md)

![Transaction overview with activity over time, a risk-score distribution and the account’s transaction totals](docs/screenshots/dashboard-overview.png)

*The screenshots follow a local example account. Its dashboard shows simulated transactions scored by the project’s trained model.*

## Try it with a new account

1. Open the dashboard and register. Save the recovery codes shown at sign-up so you can reset your password later.
2. Choose **Simulate 10 transactions** to populate the empty dashboard. The API scores historical samples and saves them to your account. **Simulate fraud burst** draws five fraud-labelled samples to make the review workflow easier to try.
3. Open **Flagged transactions** from the sidebar or the bell. Filter by risk or date, inspect a row, then choose **Confirm fraud** or **Mark legit** to save your decision.

The dashboard shows the latest 20 transactions and refreshes them every five seconds. The charts show activity over 24 hours or 30 days and how scores are distributed. **Flagged share** is the percentage sent for review. A reviewer may later mark a flagged payment as legitimate.

![Flagged transaction review screen with risk and date filters and actions for recording a decision](docs/screenshots/flagged-review.png)

On a scored historical transaction, **Why this score?** shows which input values influenced XGBoost’s prediction. If scoring is unavailable, the app keeps the transaction for manual review with an empty probability.

## Compare XGBoost and Random Forest with a CSV

XGBoost builds trees in sequence, with each new tree correcting earlier errors. The Random Forest averages predictions from 128 trees trained on different samples. The combined option gives the two models equal weight. All three choices use the same 30 input columns.

Save the [three-transaction CSV](examples/Teacher-Model-Examples.csv) using GitHub’s **Download raw file** button. Open **Batch AI analysis**, choose the file, select **Combined: XGBoost + Random Forest**, then click **Analyse CSV sample**. The results show each model’s score, their average and the reason a row was flagged.

| Example payment amount | XGBoost | Random Forest | Combined | Known historical outcome |
| ---: | ---: | ---: | ---: | --- |
| 67.00 | 0.0% | 0.7% | 0.4% | Genuine |
| 3.79 | 100.0% | 89.0% | 94.5% | Fraud |
| 89.99 | 1.9% | 52.3% | 27.1% | Genuine |

The **89.99** payment is a useful false alarm. The models disagree, and their average crosses the combined review cutoff of about 24%. The historical label tells us the payment was genuine. On the full held-out test set, this same cutoff caught 81 of 99 known frauds and flagged 14 genuine payments. [Training and evaluation](docs/RANDOM_FOREST.md)

![Batch analysis showing the two model scores, the combined decision and reasons for the three sample payments](docs/screenshots/batch-analysis-results.png)

For your own CSV, include `Time`, `V1` through `V28`, and `Amount` as numeric columns. The client sends up to the first 100 data rows to the API. Results appear on the analysis page without adding transactions to the dashboard. The [example guide](examples/README.md) includes the dataset credit and expected scores.

## Read a payment receipt

1. Download the [fictional Campus Bookshop receipt](examples/Teacher-Payment-Receipt.png). Open **Screenshot review**, select the image and choose **Read screenshot**. The reader accepts PNG, JPEG and WebP images up to 5 MB.
2. Compare the extracted text with the picture, correct any misread characters, then choose **Check receipt text**. The reader supports English and Hindi.
3. Look for **INR 1,250.00** and **Payment pending**. The result says **Needs verification**. Check for the matching credit in the receiving bank account before treating the order as paid.

![Receipt review showing the extracted payment details and checks for the sample pending transfer](docs/screenshots/receipt-review-results.png)

The image and text stay in the browser. The card models require 28 anonymised inputs that a receipt cannot supply. Receipt review explains what the visible details say and which checks the recipient can make. [How the project handles data](PRIVACY.md)

## How the parts connect

```mermaid
flowchart LR
    Browser["React dashboard"] -->|Authenticated requests| API["Python application API"]
    API -->|Accounts and review decisions| DB[("PostgreSQL")]
    API -->|Historical transaction features| ML["Model service"]
    ML -->|Scores| API
    Browser --> OCR["Receipt OCR in the browser"]
```

| Part | Technology | Responsibility |
| --- | --- | --- |
| [Website](client/README.md) | React, Vite, Tailwind CSS, Axios, Recharts, Tesseract.js | Dashboard, review queue, CSV upload and receipt reader. The responsive interface supports English and Hindi, light and dark modes, colour themes and font settings. |
| [Application API](server/README.md) | Python, FastAPI, SQLAlchemy, Alembic, PostgreSQL | Signs users in, checks account ownership, stores transactions and records review decisions. Profile updates and recovery codes are handled here. |
| [Model service](ml-service/README.md) | Python, XGBoost, scikit-learn Random Forest | Scores historical rows. Saved simulations use XGBoost. Batch analysis lets the reviewer choose either model or their 50:50 average. |
| [Deployment](render.yaml) | Render, Neon PostgreSQL, GitHub Actions | Runs the website and both Python services. CI tests the components. A separate scheduled check monitors the published services. |

The active backend is under `server/app/`. The older Express and MongoDB implementation is kept in `server/legacy-express/` for reference. For a particular route, component or response field, start with the [code guide](docs/CODE_GUIDE.md) or the [API contract](docs/API_CONTRACT.md).

## Run locally

For **all three model choices** on Windows, use Node.js 22.12 or later in the 22.x series, Python 3.12 and PostgreSQL. The trained models and classroom sample files are included in the repository.

1. Open the repository root in VS Code. Follow **Option B** in the [local setup guide](docs/LOCAL_SETUP.md) to configure PostgreSQL, apply migrations and start the two Python services. The API listens on port `5000` and the model service on `8000`. Both services need the same `ML_API_KEY`.
2. Open a new PowerShell terminal in the repository root and start the website:

   ```powershell
   cd client
   if (!(Test-Path .env)) { Copy-Item .env.example .env }
   npm ci
   npm run dev
   ```

3. Visit [localhost:5173](http://localhost:5173/). To use the Python backend, set `VITE_API_URL=http://localhost:5000` and `VITE_USE_MOCK=false` in `client/.env`. Restart Vite if you change either setting. To check the connection, open the [local API health page](http://localhost:5000/health).

**Docker option.** Option A in the same guide starts PostgreSQL, the API and the model service with `docker compose up --build -d` after you create the root `.env`. Start the website separately as above. The stock ML image packages XGBoost only. Use the native setup above to reproduce the two-model comparison.

## Payments, deployment and checks

The published configuration enables a provider-free test checkout. A successful test creates one unscored transaction. Declining or cancelling creates none, and no money changes hands. Razorpay integration is available separately. Until a merchant model is trained on labelled payment outcomes and activated, captured provider payments go to manual review. [Payment integration guide](docs/PAYMENT_HANDOFF.md)

| If you want to… | Start here |
| --- | --- |
| Deploy a copy or update the services | [Render deployment guide](docs/DEPLOYMENT.md) and [service configuration](render.yaml) |
| Check a deployment | Open [API and database health](https://credit-card-fraud-api-lacc.onrender.com/health) and [model health](https://credit-card-fraud-detection-75bx.onrender.com/health), or run `python scripts/verify_deployment.py --max-wait 120` from the repository root. Free services can take time to wake up. |
| Run the tests | [Frontend, API, model and operations checks](docs/TESTING.md) |
| Manage accounts or the database | [Security and recovery codes](SECURITY.md), [PostgreSQL setup](docs/POSTGRESQL.md) and [backups and restore checks](docs/FREE_OPERATIONS.md) |
