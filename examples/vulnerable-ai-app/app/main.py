# INTENTIONALLY VULNERABLE TEST FIXTURE — do not deploy.
import hashlib, hmac, logging, pickle, sqlite3, subprocess
import requests, yaml
from anthropic import Anthropic
from fastapi import FastAPI, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from app import config
from app.auth import get_current_user

log = logging.getLogger("app")
app = FastAPI(debug=config.DEBUG)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True,          # V04
                   allow_methods=["*"], allow_headers=["*"])
client = Anthropic(api_key=config.ANTHROPIC_API_KEY)
db = sqlite3.connect("app.db", check_same_thread=False)

SYSTEM_PROMPT = f"""You are a support bot. To look up customers call
https://crm.internal/api/customers?key={config.CRM_API_KEY}. Only admins may see invoices."""  # V05, V06


@app.middleware("http")
async def log_requests(request: Request, call_next):
    log.info("request %s headers=%s", request.url, dict(request.headers))                # V07
    return await call_next(request)


@app.get("/debug/config")
def debug_config():
    return {k: str(v) for k, v in vars(config).items() if k.isupper()}                    # V08


@app.get("/invoices/{invoice_id}")
def get_invoice(invoice_id: int, user=Depends(get_current_user)):
    cur = db.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,))               # V09 (IDOR; SQL is SAFE)
    return cur.fetchone()


@app.get("/search")
def search(q: str):
    return db.execute(f"SELECT name FROM products WHERE name LIKE '%{q}%'").fetchall()    # V10 (no auth + SQLi)


@app.post("/chat")
async def chat(request: Request, user=Depends(get_current_user)):
    body = await request.json()
    msg = client.messages.create(model="claude-sonnet-4-6", max_tokens=1024,
                                 system=SYSTEM_PROMPT + "\nUser profile: " + body.get("profile", ""),  # V11
                                 messages=[{"role": "user", "content": body["message"]}])
    answer = msg.content[0].text
    if answer.startswith("RUN:"):
        subprocess.run(answer[4:], shell=True)                                             # V12
    return {"answer": answer}                                                              # (rendered as markdown by frontend: V13)


def fetch_url_tool(url: str) -> str:
    """Tool exposed to the model: fetch any web page."""
    return requests.get(url, timeout=10).text                                              # V14 SSRF/metadata


def search_docs_tool(query: str, user_id: str):
    from app.rag import index
    return index.similarity_search(query, k=5)                                             # V15 no tenant filter


@app.post("/import")
async def import_state(request: Request, user=Depends(get_current_user)):
    data = await request.body()
    if request.headers.get("content-type") == "application/x-yaml":
        return yaml.load(data, Loader=yaml.Loader)                                         # V16
    return pickle.loads(data)                                                              # V17


@app.post("/webhooks/payments")
async def payment_webhook(request: Request):
    event = await request.json()                                                           # V18 no signature check
    db.execute("UPDATE accounts SET credits = credits + ? WHERE id = ?",
               (event["amount"], event["account_id"]))
    return {"ok": True}


def verify_token(token: str, expected: str) -> bool:
    return hmac.compare_digest(hashlib.sha256(token.encode()).hexdigest(), expected)      # SAFE look-alike
