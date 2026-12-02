# 🚀 LLM Issue Classifier API

Ein REST-basierter Python-Service zur automatisierten Klassifikation und Zusammenfassung von GitHub Issues mittels lokalem Large Language Model (Mistral über Ollama).

---

## 📌 Überblick

Dieses Projekt implementiert eine produktionsnahe API zur Verarbeitung unstrukturierter Texte von GitHub Issues. Der Service nutzt ein lokal betriebenes Large Language Model (LLM), um strukturierte Metadaten zu extrahieren und Issues automatisch zu kategorisieren.

**Zielsetzung:** Demonstration zentraler Kompetenzen im Backend- und LLM-Umfeld:
- Professionelles API-Design mit FastAPI
- Prompt Engineering für LLMs
- Datenvalidierung mit Pydantic
- Umfassende Testbarkeit

---

## ⚙️ Tech Stack

**Sprache & Frameworks:**
- Python 3.10+
- FastAPI – Modernes Web-Framework für APIs
- Pydantic – Datenvalidierung mit Type Annotations

**LLM-Infrastruktur:**
- Ollama – Lokale LLM-Laufzeitumgebung
- Mistral – Sprachmodell für die Issue-Analyse

**Testing:**
- pytest – Test-Framework für Python

**Containerisierung:**
- Docker – Container-Plattform für isolierte Bereitstellung

---

## 🧠 Funktionalität

Die API akzeptiert den Rohtext eines GitHub Issues und liefert strukturierte Metadaten im JSON-Format, z.B.:

```json
{
  "category": "bug",
  "priority": "high",
  "summary": "Crash when uploading large files",
  "confidence": 0.92
}
```

**Unterstützte Kategorien:**
- `bug` – Fehlerberichte
- `feature` – Funktionsanfragen
- `question` – Fragen
- `other` – Sonstiges

**Prioritätsstufen:**
- `low`, `medium`, `high`

---

## 📖 Installation und Usage

> **Hinweis:** Die folgende Anleitung bezieht sich primär auf Linux-Systeme. Die Schritte für macOS und Windows sind analog, wobei bei der Installation von Ollama plattformspezifische Unterschiede bestehen.

### 🔧 Voraussetzung für beide Methoden

**Ollama muss installiert und das Mistral-Modell verfügbar sein:**

1. **Ollama installieren**

   **Linux:**
   ```bash
   curl -fsSL https://ollama.com/install.sh | sh
   ```

  **Wichtig:** Mit der Installation wird ein Daemon gestartet, der dauerhaft im Hintergrund läuft.

   **Andere Plattformen:**  
   Für macOS, Windows und WSL folgen Sie dieser [Anleitung](https://llmlokal.de/ollama-tutorial)

2. **Mistral-Modell herunterladen**

   ```bash
   ollama pull mistral
   ```

---

### Option 1: Manuelle Installation

#### 1. Repository klonen

```bash
git clone git@github.com:martin-geitner/llm-issue-analyzer.git
cd llm-issue-analyzer
```

Alternativ mit GitHub CLI:
```bash
gh repo clone martin-geitner/llm-issue-analyzer
cd llm-issue-analyzer
```

#### 2. Virtuelle Python-Umgebung einrichten (empfohlen)

```bash
python -m venv venv
source venv/bin/activate
```

> **Hinweis:** Auf einigen Systemen muss `python3` statt `python` verwendet werden.

Die virtuelle Umgebung kann mit `deactivate` wieder verlassen werden.

#### 3. Abhängigkeiten installieren

```bash
pip install -e ".[dev]"
```

> **Hinweis:** Dieser Befehl installiert alle Runtime-Abhängigkeiten (FastAPI, Uvicorn, Pydantic, Requests) sowie optionale Development-Dependencies (pytest, httpx). Die `-e`-Flagge ermöglicht eine editierbare Installation, sodass Änderungen am Code ohne Neuinstallation wirksam werden. Die Abhängigkeiten werden aus der `pyproject.toml`-Datei gelesen – dem modernen Python-Standard für Paketkonfiguration.

#### 4. FastAPI-Server starten

```bash
uvicorn app.main:app --reload
```

Der Server ist anschließend unter folgender Adresse erreichbar:  
**http://localhost:8000**

Die interaktive API-Dokumentation steht unter **http://localhost:8000/docs** zur Verfügung (Swagger UI).

---

### Option 2: Docker-Installation

#### 1. Repository klonen

```bash
git clone git@github.com:martin-geitner/llm-issue-analyzer.git
cd llm-issue-analyzer
```

#### 2. Docker-Image bauen

**Für den Produktivbetrieb:**
```bash
docker build -t llm-issue-analyzer --target production .
```

**Für Tests:**
```bash
docker build -t llm-issue-analyzer-test --target test .
```

> **Hinweis:** Der Docker-Build verwendet direkt die `pyproject.toml`-Datei für die Dependency-Installation – keine separate `requirements.txt` notwendig!

#### 3. Container starten

> **Wichtig:** Der Container benötigt Zugriff auf den Ollama-Service. Stellen Sie sicher, dass Ollama auf Ihrem Host läuft.

```bash
docker run -d \
  -p 8000:8000 \
  --add-host host.docker.internal:host-gateway \
  -e OLLAMA_URL=http://host.docker.internal:11434 \
  llm-issue-analyzer
```

> **Hinweis:** Die `--network host`-Option ermöglicht dem Container, direkt auf den Ollama-Service zuzugreifen, der auf `localhost:11434` läuft.

Der Server ist anschließend unter folgender Adresse erreichbar:  
**http://localhost:8000**

Die interaktive API-Dokumentation steht unter **http://localhost:8000/docs** zur Verfügung (Swagger UI).

#### 4. Tests im Container ausführen

```bash
docker build -t llm-issue-analyzer-test --target test .
docker run llm-issue-analyzer-test
```

---

## 🔌 API-Verwendung

### Analyse-Endpoint

**POST** `/analyze`

Analysiert einen GitHub Issue und liefert strukturierte Metadaten.

**Request Body:**
```json
{
  "text": "App crashes when uploading a file larger than 10MB"
}
```

**Beispiel mit curl:**
```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "App crashes when uploading a file larger than 10MB"}'
```

**Response (Beispiel):**
```json
{
  "category": "bug",
  "priority": "high",
  "summary": "Crash when uploading large files",
  "confidence": 0.92
}
```

>**Hinweis:** Die Antworten des LLM sind nicht deterministisch und können bei wiederholten Anfragen leicht variieren.

### Validierungsregeln

- **Minimale Textlänge:** 10 Zeichen
- **Fehlerbehandlung:**
  - `422 Unprocessable Entity` – Bei ungültiger Eingabe
  - `503 Service Unavailable` – Wenn Ollama nicht erreichbar ist
  - `500 Internal Server Error` – Bei allgemeinen Serverfehlern

---

## 🧪 Tests ausführen

Das Projekt umfasst ein umfassendes Test-Suite für die API-Endpoints. Im Repository Ordner:

```bash
pytest
```

---

## 🏗️ Architektur

### Manuelle Installation

```
┌─────────────────┐
│   Client        │
│   (curl, etc.)  │
└────────┬────────┘
         │ HTTP POST /analyze
         ▼
┌─────────────────────────────────────┐
│   Python Virtual Environment        │
│  ┌───────────────────────────────┐  │
│  │  FastAPI Application          │  │
│  │  ┌─────────────────────────┐  │  │
│  │  │  Request Validation     │  │  │
│  │  │  (Pydantic Schemas)     │  │  │
│  │  └──────────┬──────────────┘  │  │
│  │             │                 │  │
│  │  ┌──────────▼──────────────┐  │  │
│  │  │  LLM Service Layer      │  │  │
│  │  │  (Prompt Engineering)   │  │  │
│  │  └──────────┬──────────────┘  │  │
│  └─────────────┼─────────────────┘  │
└────────────────┼────────────────────┘
                 │ HTTP Request
                 ▼
      ┌──────────────────┐
      │  Ollama Server   │
      │  (Mistral LLM)   │
      │  localhost:11434 │
      └──────────────────┘
```

### Docker-Installation

```
┌─────────────────┐
│   Client        │
│   (curl, etc.)  │
└────────┬────────┘
         │ HTTP POST /analyze
         ▼
┌─────────────────────────────────────┐
│   Docker Container                  │
│  ┌───────────────────────────────┐  │
│  │  FastAPI Application          │  │
│  │  ┌─────────────────────────┐  │  │
│  │  │  Request Validation     │  │  │
│  │  │  (Pydantic Schemas)     │  │  │
│  │  └──────────┬──────────────┘  │  │
│  │             │                 │  │
│  │  ┌──────────▼──────────────┐  │  │
│  │  │  LLM Service Layer      │  │  │
│  │  │  (Prompt Engineering)   │  │  │
│  │  └──────────┬──────────────┘  │  │
│  └─────────────┼─────────────────┘  │
└────────────────┼────────────────────┘
                 │ HTTP Request
                 │ (via host.docker.internal
                 │  or --network host)
                 ▼
      ┌──────────────────┐
      │  Ollama Server   │
      │  (Mistral LLM)   │
      │  localhost:11434 │
      └──────────────────┘
```

**Hinweis zur Docker-Architektur:**
- Der Docker-Container läuft isoliert vom Host-System
- Für die Kommunikation mit Ollama muss der Container Zugriff auf den Host erhalten
- Ollama muss weiterhin auf dem Host-System installiert sein und laufen

---

## 🔧 Umgebungsvariablen

| Variable | Beschreibung | Standardwert |
|----------|-------------|--------------|
| `OLLAMA_URL` | URL des Ollama-Servers | `http://localhost:11434` |

---

## 📁 Projektstruktur

```
llm-issue-analyzer/
├── app/
│   ├── main.py          # FastAPI Application & Router
│   ├── llm.py           # LLM-Integration & Prompt Engineering
│   └── schemas.py       # Pydantic Models für Validierung
├── tests/
│   └── test_api.py      # API-Endpoint Tests
├── pyproject.toml       # Projekt-Konfiguration & Dependencies
├── Dockerfile           # Multi-stage Docker Build
└── README.md            # Projektdokumentation
```

---

## 🚨 Troubleshooting

**Ollama nicht erreichbar (503 Fehler):**
- Stellen Sie sicher, dass der Ollama-Service läuft: `ollama serve`
- Prüfen Sie die URL-Konfiguration in `app/llm.py`

**Docker: Ollama-Verbindungsprobleme:**
- Stellen Sie sicher, dass Ollama auf dem Host läuft und erreichbar ist
- Prüfen Sie Firewall-Einstellungen, die Verbindungen von Docker-Containern blockieren könnten

**Modell nicht gefunden:**
- Laden Sie das Mistral-Modell: `ollama pull mistral`

**Validierungsfehler (422 Fehler):**
- Der Input-Text muss mindestens 10 Zeichen lang sein
- Das JSON-Format muss korrekt sein

**Docker Build schlägt fehl:**
- Stellen Sie sicher, dass die `pyproject.toml` korrekt konfiguriert ist
- Prüfen Sie, ob alle Dependencies in `pyproject.toml` vollständig sind

---

## 📄 Lizenz

Dieses Projekt steht unter der MIT-Lizenz – siehe [LICENSE](LICENSE) Datei für Details.

---

## 🤝 Beiträge

Beiträge sind willkommen! Bitte erstellen Sie zunächst ein Issue, um größere Änderungen zu diskutieren.