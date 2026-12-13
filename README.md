<p align="center">
  <img src="docs/logo.png" alt="My Card Studio" width="480" />
</p>

# ADK Card Assistant API

FastAPI service powering a conversational assistant for card game design. Users can generate card images, brainstorm card ideas, and create game rules — all through a single `/chat` endpoint backed by a multi-agent system built on Google ADK and Gemini.

2025 project — backend for [my-cardstudio.com](https://my-cardstudio.com/).

## Multi-Agent Architecture

### Agent Hierarchy

The system is organized as a **routing tree**: a top-level `RouterAgent` receives every request and delegates to the right specialist agent or pipeline.

```mermaid
graph TD
    API["API  ·  POST /chat"]
    Router["RouterAgent\n──────────────\nInterprets intent\nRoutes to specialists"]

    subgraph image ["Image generation"]
        direction TB
        ImageOrch["ImageOrchestratorAgent\n──────────────\nManages the image flow"]
        FaceAnalysis["FaceImageAnalysisAgent\n──────────────\nValidates portrait photo"]
        PromptCreator["PromptGenerationAgent\n──────────────\nBuilds the image prompt"]
        ImageOrch -->|"portrait provided"| FaceAnalysis
        ImageOrch -->|"builds prompt"| PromptCreator
    end

    subgraph content ["Card content"]
        direction TB
        CardIdeas["CardIdeasAgent\n──────────────\nProposes 3 card ideas"]
        Pipeline["Rules pipeline  SequentialAgent"]
        GameRules["GameRulesAgent\n──────────────\nDrafts rules & card text"]
        CardModif["CardModificationAgent\n──────────────\nApplies visual formatting\n& custom elements"]
        Pipeline --> GameRules --> CardModif
    end

    API --> Router
    Router -->|"image request"| ImageOrch
    Router -->|"card ideas"| CardIdeas
    Router -->|"rules + layout"| Pipeline
    Router -->|"layout only"| CardModif

    style Router fill:#dbeafe,stroke:#3b82f6
    style ImageOrch fill:#fef9c3,stroke:#ca8a04
    style FaceAnalysis fill:#fef3c7,stroke:#d97706
    style PromptCreator fill:#fef3c7,stroke:#d97706
    style CardIdeas fill:#dcfce7,stroke:#16a34a
    style Pipeline fill:#f0fdf4,stroke:#86efac,stroke-dasharray:5 5
    style GameRules fill:#dcfce7,stroke:#16a34a
    style CardModif fill:#dcfce7,stroke:#16a34a
    style API fill:#f1f5f9,stroke:#94a3b8
```


### Request Flow

```mermaid
sequenceDiagram
    participant F as Frontend
    participant A as API
    participant R as RouterAgent

    F->>A: POST /chat<br/>{messages, deck_metadata, current_card_id,<br/>face_base64?, current_card_base64?}
    A->>A: Auth · ACL · build session state
    A->>R: Run agent workflow

    alt Image generation
        R-)R: ImageOrchestratorAgent
        note right of R: → FaceImageAnalysisAgent (if portrait)<br/>→ PromptGenerationAgent<br/>← {prompt, image_model, generate_image}
    else Card ideas
        R-)R: CardIdeasAgent
        note right of R: ← {card_list}
    else Rules + layout
        R-)R: GameRulesAgent → CardModificationAgent
        note right of R: ← {card_metadata_modified}
    else Layout only
        R-)R: CardModificationAgent
        note right of R: ← {card_metadata_modified}
    end

    R-->>A: Structured JSON response
    A->>A: Post-process · finalize deck state · log
    A-->>F: ChatResponse
```

---

## API

### `POST /chat`

Minimal example:
```json
// Request
{
  "messages": [{"role": "user", "content": "Make her look younger"}],
  "message_context": "card_editor",
  "message_run_button": "generate",
  "current_card_id": "card_123",
  "current_card_base64": "<base64 card image>",
  "current_deck_metadata": "{\"deck_name\": \"My Deck\", \"cards\": [...]}",
  "user_memory": "{\"preferences\": {}}",
  "user_firstname": "Alex"
}

// Response
{
  "response": "Sure, generating a younger version now.",
  "prompt": "a young woman, fantasy portrait, ...",
  "image_model": "character_from_image",
  "generate_image": true,
  "deck_metadata": { "...": "..." },
  "is_deck_modified": false
}
```

Full request/response schema (all fields, required vs. optional, types): see the live Swagger UI at `/docs` (OpenAPI JSON at `/openapi.json`).

### `GET /warm-up`

Cloud Run warm-up endpoint (requires Bearer token).

---

## Project Structure

```
api-card-assistant/
├── app/
│   ├── agents/              # All ADK agents
│   │   ├── router_agent.py
│   │   ├── image_orchestrator_agent.py
│   │   ├── face_analysis_agent.py
│   │   ├── image_prompt_creator.py
│   │   ├── card_ideas_agent.py
│   │   ├── game_rules_agent.py
│   │   └── card_modification_agent.py
│   ├── callbacks/           # Context injection hooks
│   ├── guardrails/          # Input message guardrails
│   ├── prompts/             # Shared assistant context/prompt fragments
│   ├── schemas/             # Pydantic models (request/response + agent I/O)
│   ├── tools/               # FunctionTools exposed to agents
│   ├── source_processing/   # Offline scripts to build catalog JSON files
│   │   ├── scripts/         # batch scripts (image analysis, compilation)
│   │   └── data/            # generated JSON catalogs read by app/ at runtime
│   ├── acl/                 # User access control
│   ├── monitoring/          # OpenTelemetry + BigQuery logging
│   ├── auth.py              # Bearer token verification
│   ├── settings.py          # pydantic-settings configuration
│   ├── main.py              # FastAPI app, session init, response finalization
│   └── utils.py
├── tests/
│   ├── unit/
│   └── integration/         # HTTP tests against a running instance (test_trigger_api.py)
├── evaluation/              # Standalone agent trace evaluation pipeline (not pytest)
│   ├── evalset/             # Eval cases (input + expected routing/response)
│   ├── fixtures/            # Shared sample deck/template data for eval cases
│   ├── runner.py            # Replays a case through the real agent, captures its trace
│   └── evaluation.py        # Scores traces with Vertex AI (routing, safety, instruction-following)
├── Dockerfile
├── cloudbuild.yaml
└── pyproject.toml
```

---

## Environment Variables

Create the local environment file from the example, then fill in the required values:

```bash
cp .env.example .env
```

---

## Local Development

```bash
make install
make run
```

API available at http://127.0.0.1:5000. See [Makefile](./Makefile) for the other development commands.

---

## Agent Evaluation

`evaluation/` replays `evaluation/evalset/` through the real agent and checks the router's tool-call trajectory via Vertex AI Evaluation. Standalone, not pytest:

```bash
make eval
```

Also runs as part of `make test-integration`.

To add a new case, drop a JSON file in `evaluation/evalset/` (see the existing files for the shape: `input` messages/context, `expected.reference_trajectory`).

---

## Deployment prerequisites

Create the API token secret before the first deploy. The Cloud Build deploy step does not pass `--set-secrets`, so attach the secret to the Cloud Run service when configuring it for the first time. Cloud Run carries that configuration forward on subsequent revisions:

```bash
openssl rand -base64 32 | gcloud secrets create api-card-assistant-token --data-file=-
```

Grant the Cloud Run service account permission to read the secret:

```bash
gcloud secrets add-iam-policy-binding api-card-assistant-token \
  --member="serviceAccount:api-card-assistant@<PROJECT_ID>.iam.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"
```

## CI/CD (`cloudbuild.yaml`)

The Cloud Build pipeline runs on every build:

1. Ruff lint and format checks
2. Secret scan (`gitleaks`)
3. Unit tests (`pytest tests/unit`)
4. Docker image build and push to Container Registry (`eu.gcr.io/$PROJECT_ID/api-card-assistant`, tagged with `$SHORT_SHA` and `latest`)
5. Deployment to Cloud Run

## Before deploying

Run the local checks before pushing changes. Cloud Build runs checks again before deployment.

```bash
make precommit
make test-unit
make test-integration
```

Optionally, run `make eval` to re-score the agent's routing/response quality with Vertex AI Evaluation (costs API usage, not required before every push).

Cloud Run is publicly reachable (`--allow-unauthenticated`); requests are authenticated by the API token checked in `app/auth.py`.
