# Full Stack Nginx + React + FastAPI + PostgreSQL

This project is a high-performance, secure, and production-ready web application stack. It features a React frontend, a FastAPI backend, and a PostgreSQL database, all orchestrated with Docker Compose and fronted by a hardened Nginx server.

## 🚀 Quick Start
1.  **Run the Stack**:
    ```bash
    docker-compose up --build
    ```
2.  **Access the App**:
    - **Frontend**: [http://localhost](http://localhost)
    - **API Docs**: [http://localhost/docs](http://localhost/docs)

---

## 🛡️ Nginx Configuration Explained

The `frontend/nginx.conf` file is the heart of our security and performance strategy. Here is a breakdown of what each section does:

### 1. Rate Limiting (`limit_req_zone`)
- **What it does**: Creates a memory zone named `api_limit` to track visitor IP addresses.
- **Why**: To prevent abuse and DoS (Denial of Service) attacks.
- **Config**: We allow **10 requests per second** per IP address.

### 2. Bot Filtering (`map ... $bad_bot`)
- **What it does**: Inspects the `User-Agent` header of every incoming request.
- **Why**: To block malicious scrapers, scanners, and automated scripts (like `sqlmap`, `nikto`, `scrapy`).
- **Action**: If a match is found (e.g., a Python script or hacking tool), Nginx immediately returns a `403 Forbidden` error.

### 3. Security Hardening
Inside the `server` block, we apply several layers of protection:
-   **`server_tokens off`**: Hides the Nginx version number so attackers don't know the specific vulnerabilities of your server version.
-   **Security Headers**:
    -   `X-Frame-Options`: Stops other sites from embedding your site in an iframe (prevents Clickjacking).
    -   `X-Content-Type-Options`: Prevents the browser from "guessing" the file type (prevents MIME sniffing attacks).
    -   `X-XSS-Protection`: Activates the browser's built-in Cross-Site Scripting filter.
    -   `Content-Security-Policy (CSP)`: A strict rule set that only allows scripts, styles, and images from your own domain (and internal API). This effectively mitigates XSS attacks.
-   **Buffer Limits**: Restricts the size of request bodies and headers to prevent Buffer Overflow attacks and large payload abuse.
-   **Timeouts**: Aggressive timeouts (10-15s) are set to drop slow connections, mitigating Slowloris attacks that try to exhaust server resources.
-   **Hidden File Blocking**: Any request starting with a dot (e.g., `.env`, `.git`) is strictly denied.

### 4. Application Routing
-   **Frontend (`/`)**: Serves the static React files (`index.html`, JS, CSS). It supports Single Page Application (SPA) routing by redirecting unknown paths to `index.html`.
-   **Backend Proxy (`/users/`, `/docs`)**:
    -   Forwards API requests to the internal FastAPI container (`http://backend:8000`).
    -   **Applies Rate Limiting**: The `api_limit` zone is active here with a `burst=20`. This means users can briefly exceed the 10 req/s limit (up to 20 extra requests) to handle legitimate traffic spikes (like loading a dashboard), but sustained abuse will be blocked.
    -   **Hides Internal Headers**: Strips sensitive headers like `X-Powered-By` from the backend response before sending it to the client.

---

## 🏗️ Architecture
-   **Frontend**: React (Vite) -> Built into static files -> Served by Nginx (Alpine).
-   **Backend**: FastAPI (Python 3.12) -> Running on Uvicorn.
-   **Database**: PostgreSQL 17 -> Persisted via Docker Volume.
-   **Network**: All services communicate on an internal Docker network; only Nginx (Port 80) is exposed to the host.
