# Supabase FastMCP Server on Azure

A Python MCP server that lets an AI agent create, read, update and delete customer records in Supabase. It runs on Azure Container Apps and connects to a Microsoft Foundry agent.

> **Lab project:** the server has no authentication. Anyone who can reach its URL can read, change or delete customers. Read [Security](#security) before you deploy it.

## Architecture

```mermaid
flowchart LR
    U[User] --> A[Foundry agent<br/>gpt-5.4-mini]
    A -->|MCP over HTTPS| S[FastMCP server<br/>Azure Container Apps]
    S --> D[(Supabase<br/>customers table)]
    R[Azure Container Registry] -->|Docker image| S
```

## Tools

| Tool | Inputs | What it does |
|---|---|---|
| `create_customer` | `name`, `email` | Adds a customer |
| `get_customer` | `customer_id` | Returns one customer |
| `update_customer` | `customer_id`, optional `name` and `email` | Changes the fields you supply |
| `delete_customer` | `customer_id` | Permanently deletes a customer |

Every tool returns `success: true` or `success: false`, with a message or error when something goes wrong.

## Project structure

```text
.
├── README.md
├── doc/                          Guides and presentation
└── supabase-fastmcp-server/
    ├── server.py                 MCP server and tools
    ├── requirements.txt
    ├── Dockerfile
    └── .env.example              Template for your settings
```

## Prerequisites

- Python 3.12 or later
- A Supabase project
- Node.js, for MCP Inspector
- Docker and Azure CLI, for deployment

## Run locally

### 1. Create the table

Run this in the Supabase SQL Editor:

```sql
CREATE TABLE customers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

ALTER TABLE customers ENABLE ROW LEVEL SECURITY;
GRANT SELECT, INSERT, UPDATE, DELETE ON customers TO service_role;
```

### 2. Install the dependencies

These commands are for Windows PowerShell:

```powershell
cd supabase-fastmcp-server
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

On macOS or Linux, activate with `source .venv/bin/activate` and copy with `cp .env.example .env`.

### 3. Add your settings

Edit `.env`:

```text
SUPABASE_URL=https://YOUR_PROJECT_ID.supabase.co
SUPABASE_KEY=YOUR_SERVER_SIDE_SUPABASE_KEY
```

Use the server-side secret key and never commit `.env`.

### 4. Start the server

```powershell
python server.py
```

The MCP endpoint is `http://localhost:8000/mcp`. A normal browser shows an error there because the endpoint only answers MCP clients.

### 5. Test it

List the tools from a second terminal:

```powershell
npx -y @modelcontextprotocol/inspector --cli http://localhost:8000/mcp --transport http --method tools/list
```

For the browser version, run `npx @modelcontextprotocol/inspector` and connect with Streamable HTTP.

## Run with Docker

From the `supabase-fastmcp-server` folder:

```powershell
docker build -t supabase-fastmcp:v1 .
docker run -d --name supabase-mcp -p 8000:8000 --env-file .env supabase-fastmcp:v1
```

## Deploy to Azure

1. Push the image to Azure Container Registry.
2. Create a Container App from the image with HTTP ingress on target port `8000`.
3. Restrict access to the app.
4. Store the Supabase URL and key as Container Apps secrets, and reference them from `SUPABASE_URL` and `SUPABASE_KEY`.
5. Set minimum and maximum replicas to `1`, because MCP sessions are kept in memory.
6. In Microsoft Foundry, add an MCP tool to your agent with the URL `https://YOUR_APP_DOMAIN/mcp`.

An IP restriction that allows only your own address also blocks Foundry. The deployment guide explains how to handle this during a lab test.

## Documentation

| File | Contents |
|---|---|
| [Deployment steps (PDF)](doc/supabase_fastmcp_aca_deployment_steps.pdf) | Azure and Foundry steps, with Foundry screenshots |
| [Presentation (PPTX)](doc/Supabase_FastMCP_Azure_Foundry.pptx) | Use case, architecture diagrams and step screenshots |
| [Original project guide (PDF)](doc/supabase_fastmcp_azure_container_apps_guide.pdf) | The guide this project is based on |

## Security

Before using this with real customer data:

- Add authentication to the MCP server.
- Keep the Supabase key in a secret store, and replace it if it is ever exposed.
- Use a database role with fewer permissions. The server-side key bypasses Row Level Security.
- Require approval for tool calls that change or delete data.
- Return general error messages instead of raw database errors.
