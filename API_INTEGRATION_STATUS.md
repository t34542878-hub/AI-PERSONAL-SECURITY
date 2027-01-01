# AI PERSONAL SECURITY — API Integration Status (Ecosystem 2.0)

> **Policy:** No fake APIs, fabricated responses, or hidden mocks. Every integration reports its true runtime configuration state via `GET /api/v1/api-management/providers` and `GET /api/v1/system/status`.

## 1. AI Intelligence APIs
| Provider | Env Variable | Status | Adapter Location |
|---|---|---|---|
| OpenAI API | `OPENAI_API_KEY` | Ready (add key to enable live calls) | `backend/app/ai_providers.py` |
| Google Gemini API | `GEMINI_API_KEY` | Ready (add key to enable live calls) | `backend/app/ai_providers.py` |
| Anthropic Claude API | `ANTHROPIC_API_KEY` | Ready (add key to enable live calls) | `backend/app/ai_providers.py` |
| Groq API | `GROQ_API_KEY` | Ready (add key to enable live calls) | `backend/app/ai_providers.py` |
| Ollama Local LLM | `OLLAMA_BASE_URL` | Ready (default `http://127.0.0.1:11434`) | `backend/app/ai_providers.py` |

## 2. Cybersecurity & Network Security APIs
| Provider | Env Variable | Status | Adapter Location |
|---|---|---|---|
| VirusTotal API | `VIRUSTOTAL_API_KEY` | Ready (add key to enable) | `backend/app/cyber_intel.py` |
| Google Safe Browsing | `SAFE_BROWSING_API_KEY` | Ready (add key to enable) | `backend/app/cyber_intel.py` |
| AbuseIPDB API | `ABUSEIPDB_API_KEY` | Ready (SSRF-guarded public IPs only) | `backend/app/cyber_intel.py` |
| URLhaus Threat Intel | `URLHAUS_AUTH_KEY` | Registered in API Management Center | `backend/app/routers/api_management.py` |
| Have I Been Pwned | `HIBP_API_KEY` | Ready (add key to enable) | `backend/app/cyber_intel.py` |
| IPinfo API | `IPINFO_TOKEN` | Ready (SSRF-guarded public IPs only) | `backend/app/cyber_intel.py` |
| Domain DNS Security | Built-in (`socket.getaddrinfo`) | **Active** | `backend/app/cyber_intel.py` |
