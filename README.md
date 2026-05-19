# Email Assistant (Agentic AI)

A CLI “Email Assistant” that connects to an IMAP mailbox, lists unread emails, reads an email by UID, and summarizes it using an LLM (Groq via LangChain).

## Features
- **List unread emails** (metadata only)
- **Read email** by UID (UID-based lookup)
- **Summarize email** by UID using an LLM
- **Free-form chat** fallback to the LLM

## Repo Layout
- `main.py` – application entry point (IMAP + CLI + LLM logic)
- `requirements.txt` – Python dependencies
- `Dockerfile` – container image build
- `deployment.yaml` – Kubernetes Deployment (interactive CLI)
- `secret.yaml` – Kubernetes Secret (IMAP + Groq credentials)

## How it works

### Environment variables
Provide the following values via environment variables (for example, using your shell exports / Kubernetes env injection). The app expects them to be set at runtime.

Note: `.env` files are intentionally ignored by this repo’s documentation—use environment variables instead.

Required variables:
- `IMAP_HOST` – IMAP server host (e.g., `imap.gmail.com`)
- `IMAP_USER` – mailbox username/email
- `IMAP_PASSWORD` – mailbox password/app password
- `GROQ_API_KEY` – API key for Groq

The IMAP folder is hardcoded in code as:
- `INBOX`

### LLM integration
- Model is set in code as `CHAT_MODEL = "llama-3.1-8b-instant"`
- Uses `langchain_groq.ChatGroq` and calls:
  - `raw_llm.invoke([HumanMessage(content=...)])`

## CLI Usage
Run the app and type commands when prompted.

### Examples
- `list 5 emails`
- `show 10 unread mails`
- `read email 123`
- `summarize mail 123`
- `quit` / `exit`

### Supported commands
- **quit/exit**: exits the program
- **list/show/display + email/mail**: lists unread emails (defaults to 5 if no number is provided)
- **read/open + email/mail**: reads an email by UID
- **summarize/summary + email/mail**: summarizes an email by UID
- **anything else**: sent to the LLM as chat

## Run locally
1. Set environment variables (example format):
   ```bash
   export IMAP_HOST="imap.gmail.com"
   export IMAP_USER="your_email@gmail.com"
   export IMAP_PASSWORD="your_app_password"
   export GROQ_API_KEY="your_groq_api_key"
   ```
   > Sample `.env` format (not used by this repo’s docs):
   > ```
   > IMAP_HOST=imap.gmail.com
   > IMAP_USER=your_email@gmail.com
   > IMAP_PASSWORD=your_app_password
   > GROQ_API_KEY=your_groq_api_key
   > ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start:
   ```bash
   python3 main.py
   ```


## Run on Kubernetes
### 1) Create a sample `secret.yaml`
Create a `secret.yaml` file with this folder format and contents:
- Kubernetes secret manifest: `secret.yaml`
  - contains only IMAP + Groq credentials

Example `secret.yaml`:
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: email-assistant-secret
type: Opaque

stringData:
  IMAP_HOST: imap.gmail.com
  IMAP_USER: your_email@gmail.com
  IMAP_PASSWORD: your_app_password
  GROQ_API_KEY: your_groq_api_key
```

> Note: do not commit real secrets to git.

### 2) Apply the manifests
1. Apply the secret:
   ```bash
   kubectl apply -f secret.yaml
   ```
2. Apply the deployment:
   ```bash
   kubectl apply -f deployment.yaml
   ```
3. Attach to the pod for the interactive CLI:
   ```bash
   kubectl get pods
   kubectl exec -it <pod-name> -- python3 main.py
   ```


## Security notes
- `secret.yaml` currently contains credential placeholders/values.
  - Do **not** commit real secrets to version control.
  - Prefer using external secret stores or CI/CD secret injection.

## Docker notes
- The `Dockerfile` installs only a subset of dependencies.
- If you add more imports to `main.py`, consider switching to `pip install -r requirements.txt` in the Dockerfile to keep the image consistent.

