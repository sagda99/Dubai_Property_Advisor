# Dubai Property Dashboard + AI Advisor

A web dashboard over 12 aggregated Dubai Land Department datasets, with a chat widget (English/Arabic).

### dashboard
![Screenshot 2026-12-30 212851.png](../../OneDrive/Desktop/projects%20ss/Screenshot%202026-12-30%20212851.png)


### chatbot

![Screenshot 2026-12-30 212952.png](../../OneDrive/Desktop/projects%20ss/Screenshot%202026-12-30%20212952.png)

- **Dashboard:** Dubai market history, plus every community ranked by median price (click any column to
  reverse or change the order), with price per sqft change, annual rent, gross yield and sales.
- **Community details:** click a row for price-per-sqft history by year and a bedroom breakdown.
- **Chat:** the round button at the bottom left opens a narrow panel on the left. Qwen picks fixed query
  functions, ClickHouse supplies every number.

**Important:** the data is aggregated by community. It has no individual properties, listings, photos or
asking prices, so the dashboard ranks *communities*, not single apartments.

    Browser -> FastAPI (serves the page and /api/*) -> ClickHouse Cloud
                          \-> Qwen (OpenAI-compatible API) for /api/chat

## 1. Run locally (no Docker)
    python -m venv .venv
    .venv\Scripts\activate                 # Mac/Linux: source .venv/bin/activate
    pip install -r requirements.txt -r requirements-dev.txt
    copy .env.example .env                 # Mac/Linux: cp .env.example .env
Fill in `.env`. If your database is already loaded from the earlier version, skip to the last command.
Otherwise load it once:

    python -m src.data.clean_data
    python -m src.database.create_tables
    python -m src.database.load_data
    (create the read-only user, see below)
    uvicorn src.api.main:app --reload

Open http://localhost:8000. The old Gradio app and port 7860 are gone: one server does everything.

Read-only database user (run in the ClickHouse SQL console, with your own password):

    CREATE USER advisor_ro IDENTIFIED BY 'choose-a-strong-password'
      SETTINGS max_execution_time = 10, max_result_rows = 10000, readonly = 2;
    GRANT SELECT ON dubai_real_estate.* TO advisor_ro;

## 2. Choose the AI model
- **Local Ollama:** `ollama pull qwen3:8b`, keep the `.env` defaults, and use `LLM_NO_THINK=1` for faster
  answers. Needs a strong PC; the dashboard itself works without it.
- **Hosted Qwen (recommended online):** your public server won't run an 8B model. Use an OpenAI-compatible
  Qwen API, for example Alibaba Cloud Model Studio (DashScope). Create an API key in its console, then set
  `LLM_BASE_URL` (the compatible-mode URL shown in its docs for your region), `LLM_API_KEY`, and `LLM_MODEL`
  (for example `qwen-plus`). Check the console for current model names and prices.

## 3. Docker
Install Docker Desktop, then in the project folder (with `.env` filled in):

    docker compose up --build
Open http://localhost:8000. Stop with Ctrl+C. Useful commands:

    docker compose up -d --build     # run in background
    docker compose logs -f app       # see errors
    docker compose down              # stop

Inside Docker, `localhost` means the container itself. Use a hosted LLM, or run Ollama as well:

    docker compose --profile local-llm up -d --build
    docker compose exec ollama ollama pull qwen3:8b
and set `LLM_BASE_URL=http://ollama:11434/v1` in `.env`. The database stays in ClickHouse Cloud, and the
image contains no secrets (`.env` is passed in at run time, never copied into the image).

## 4. Get a public URL

**Option A, easiest: Render** (gives `https://your-app.onrender.com`)
1. Push the project to a **private** GitHub repository. `.env` is ignored by git; never commit it.
2. On render.com: New > Web Service > connect the repository. Render detects the `Dockerfile`
   (or use New > Blueprint, which reads `render.yaml`).
3. Add every variable from `.env.example` under Environment, using the hosted LLM values. Do not set `PORT`.
4. Set the health check path to `/health`, deploy, and open the URL when the build finishes.
5. Custom domain: Settings > Custom Domains, then add the DNS record Render tells you to.
Free plans sleep after inactivity, so the first visit can be slow. Railway and Fly.io work the same way
with this Dockerfile.

**Option B: your own server (VPS) with HTTPS**
1. Rent a small Linux server, install Docker, and clone the project onto it. Create `.env` on the server.
2. Point your domain's DNS A record at the server's IP address and open ports 80 and 443.
3. Put your domain in `Caddyfile`, then run:

       docker compose --profile https up -d --build
   Caddy gets and renews the HTTPS certificate automatically.

**Both options:** ClickHouse Cloud must accept connections from your host. Check *Settings > Security > IP
Access List*, and allow access from anywhere unless you know the host's fixed addresses. Chat is limited to
`CHAT_LIMIT_PER_MIN` questions per IP (default 6) to protect your model bill. Keep data and API keys
out of GitHub.

## 5. Tests
    python -m pytest
    RUN_DB_TESTS=1 python -m pytest        # PowerShell: $env:RUN_DB_TESTS=1; python -m pytest
    python -m tests.evaluate               # needs database and model

## 6. Document search (RAG, optional)
Answers rules and procedures (tenancy, ownership, notices) from documents. Numbers still come from the database.

    pip install -r requirements-rag.txt
1. Download the official PDFs yourself from dubailand.gov.ae and put them in `data/docs`
   (they are git-ignored; check the site's terms before publishing them). Describe each file in
   `data/docs/sources.json` and `data/docs/SOURCES.md` (title, official or not).
2. Some official PDFs contain only page images. Install Tesseract with Arabic data and run
   `python -m src.rag.ocr`. OCR can misread numbers, so check the output. The included
   `*.ocr.txt` files are used automatically instead of the PDF.
3. Index: `python -m src.rag.ingest` (the first run downloads an embedding model of several hundred MB).
4. Check retrieval: `python -m tests.eval_rag`. Report the real hit rate, nothing more.
The index lives in `data/chroma` and works locally and in Docker. It is not set up for Vercel.

## 7. Project layout
    web/index.html          dashboard and chat widget (one file, charts via Chart.js from a CDN)
    src/api/main.py         API and static file serving
    src/queries/            fixed, parameterised SQL functions
    src/ai/                 Qwen tool calling and community aliases
    src/rag/                optional document search (pip install -r requirements-rag.txt)
    Dockerfile, docker-compose.yml, Caddyfile, render.yaml

## Notes
- The top of the price ranking can include communities with few sales; check the Sales column.
- The dashboard loads Chart.js from cdnjs, so the browser needs internet access.
- Refresh data: rerun download, clean, create_tables, load_data (tables are briefly empty).
- Not yet included: user accounts, per-project pages, map view, price-drop alerts.

## Attribution
Data Dubai (datadubai.ae), Continental Club Property, based on Dubai Land Department open data,
CC BY 4.0. Not an official DLD product. Update the data-through date when you refresh.
