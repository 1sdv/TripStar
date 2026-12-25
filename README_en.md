<div align="center" style="display: flex; justify-content: center; align-items: center; gap: 2px;">
  <img width="400" alt="brand" src="https://github.com/user-attachments/assets/50c490da-9042-4661-bf8f-f7fd8084a506" />
</div>
<p align="center">
  <img src="https://img.shields.io/badge/license-GPL--2.0-orange">
  <img src="https://img.shields.io/badge/version-v2.1.0-green">
  <img src="https://img.shields.io/badge/Docker-Build-blue?logo=docker">
  <img src="https://img.shields.io/badge/python-3.10+-blue.svg">
  <img src="https://img.shields.io/badge/vue-3.x-brightgreen.svg">
  <img src="https://img.shields.io/badge/FastAPI-0.100+-teal.svg">
</p>

<div align="center">

[🇨🇳 中文](README.md) | [🇺🇸 English](README_en.md) | [🇯🇵 日本語](README_ja.md)

<a href="https://cloud.tencent.com/act/cps/redirect?redirect=2446&cps_key=9a4455226435e3b5dfca316368d709ef&from=console">
  <img width="106" height="53" alt="rhino-design-300x250x2" src="https://github.com/user-attachments/assets/bf162409-1554-41f3-a850-58784794cc9b" />
</a>

# TripStar – AI Travel Agent
**A collaborative multi-agent travel planning platform built on HelloAgents**
</div>



> [!IMPORTANT]
>
> Deploy TripStar locally to try it out. Configure the relevant API keys to explore the full range of features.
> Plan your trip, see attractions on a map, review your budget and browse daily itineraries with summaries, transport options, recommended hotels, attractions (addresses, visit times, descriptions and booking reminders) and meals. You can also check the weather, explore a knowledge graph and chat with your AI travel companion.

## Project Overview

**TripStar (旅途星辰)** is an AI travel planning app built on the HelloAgents framework. It brings multiple agents together to help travelers manage information overload and avoid decision fatigue when planning a trip.

TripStar combines **large language models (LLMs)** with a **multi-agent architecture** to go beyond traditional travel guide sites. Like an experienced travel concierge, it considers your transport preferences, accommodation style, interests and special requirements. It automatically searches for travel information, checks local weather, selects hotels and finds the best route between sights to **put together a travel guide quickly**.

### Key Features

* **Xiaohongshu integration** — An LLM distills firsthand travel accounts on Xiaohongshu into recommendations, tips on places to visit and pitfalls to avoid. Live image searches bring in recent photos taken by travelers at each attraction.
* **Booking reminders** — TripStar identifies attractions that travelers say require advance booking, such as the Forbidden City and the Shaanxi History Museum. It highlights booking requirements and where to reserve on itinerary cards so you can avoid a wasted trip.
* **Multilingual support** — TripStar integrates Vue I18n and adapts both LLM prompts and knowledge graph labels to your language. Switch between Chinese, English and Japanese across the interface and AI chat. Generated itineraries are automatically translated into the selected language.
* **Two interactive map engines** — TripStar switches between **Google Maps** and **AMap (Gaode)** with automatic fallback. It uses Google Maps abroad and falls back to AMap in China. Custom map colors and routes drawn from actual coordinates show the start, sights and destination at a glance.
* **Detailed budget dashboard** — See admission fees, meals, accommodation and transport costs together in a clear breakdown that helps you stay on budget.
* **Map services and itinerary planning** — The backend queries map REST APIs for forecasts and hotels. The planning agent combines the results with attractions to build the itinerary.
* **Knowledge graph** — TripStar turns itinerary data into a live graph showing how cities, days, stops and budgets relate to one another.
* **AI travel companion** — Once the report is ready, open the floating chat in the lower-left corner. The AI remembers your full itinerary, so you can ask follow-up questions about ticket prices or whether a stop suits your needs.
* **Multi-city trips** — Add cities and set the number of days in each. TripStar calculates the total length of your trip, suggests transport on transfer days, lists intercity fares separately and displays weather by city. The knowledge graph shows the complete route across cities.
* **Preference memory** — Each user has a weighted store of travel preferences with decay and top-K retrieval. When enabled, TripStar extracts, scores and stores stable preferences after successfully generating an itinerary. It adds the highest-weighted preferences to the agent prompt for your next trip to tailor recommendations to your habits.
* **Dark glassmorphism** — A redesigned dark interface uses translucent glass effects for an immersive, refined look.
---
> For example, to plan a trip to Xi’an, China, enter your destination, dates and preferences. Once the itinerary is ready, you can see how to visit the sights on foot or by car at a glance.
<img width="1236" height="545" alt="image" src="https://github.com/user-attachments/assets/f99c6d23-d0ac-447f-a683-b2133f918159" />
<img width="1243" height="538" alt="image" src="https://github.com/user-attachments/assets/fc31d735-66be-4c5c-b266-5f4806241bea" />



## System Architecture

TripStar separates the frontend and backend into three layers — a Vue user interface, FastAPI backend services and an inference layer powered by LLMs and agents.

```mermaid
sequenceDiagram
    autonumber

    participant Client as Frontend (User)
    participant Route as api/routes/trip.py
    participant Planner as trip_planner_agent.py
    participant XHS as xhs_service.py
    participant Maps as map_dispatcher.py
    participant LLM as llm_service.py
    participant POI as api/routes/poi.py
    participant KG as knowledge_graph_service.py

    Client->>Route: POST /api/trip/plan (city, days, preferences)
    Route-->>Client: Return task_id & ws_url
    Route->>Planner: Start async task _run_trip_planning(request)
    Client->>Route: Subscribe to /ws/{task_id} via WebSocket
    Note right of Route: Push processing/progress updates over WebSocket in real time

    rect rgb(240, 248, 255)
        Note over Planner, LLM: Concurrent phase (optimized with asyncio.gather)

        par [1/3] Extract attractions via the native Xiaohongshu API
            Planner->>XHS: search_xhs_attractions(city, keywords, lang)
            XHS->>XHS: XhsNativeClient uses signed requests with SSR scraping as fallback
            XHS->>LLM: Send raw travel notes and prompt for a JSON array of attractions
            LLM-->>XHS: [{"name": "Forbidden City", "duration": 120, ...}]

            loop Look up coordinates for each extracted attraction
                XHS->>Maps: geocode_unified(name, city)
                Note right of Maps: Try Google geocoding first, then AMap REST on failure
                Maps-->>XHS: Coordinates {longitude, latitude}
            end
            XHS-->>Planner: Combine candidate attractions from Xiaohongshu into text

        and [2/3] Weather lookup
            Planner->>Maps: _query_map(city)
            Note right of Maps: Google Weather API / AMap REST
            Maps-->>Planner: Return the weather forecast
            Note right of Planner: If the Google API fails, automatically call the AMap weather REST API

        and [3/3] Hotel search
            Planner->>Maps: _query_map(city, accommodation)
            Note right of Maps: Google Places API / AMap REST
            Maps-->>Planner: Return a list of hotels
        end
    end

    rect rgb(255, 240, 245)
        Note over Planner, LLM: Sequential aggregation and final planning
        Planner->>LLM: Combine attractions, weather and hotels in the final planner prompt
        LLM-->>Planner: [High risk] Return a deeply nested JSON string with itinerary, budget and more

        Planner->>Planner: Fault-tolerant parsing with _parse_response()
        Note right of Planner: 1. Remove stray characters<br>2. Fix unescaped quotes<br>3. Close brackets in truncated output<br>4. Try brute-force extraction<br>5. Ask the LLM to repair the output if all else fails
    end

    Planner->>KG: build_knowledge_graph(trip_plan, lang)
    Note right of KG: Extract nodes and edges for cities, days, attractions, budgets and tips, then translate labels
    KG-->>Planner: graph_data (nodes, edges, categories)

    Planner-->>Route: Return the complete TripPlanResponse structure
    Route->>Route: Persist to disk with _update_task_state(status="completed")
    Route-->>Client: Push the successful result via WebSocket (plan JSON and graph topology)

    rect rgb(240, 255, 240)
        Note over Client, XHS: Asynchronous frontend lazy loading of attraction photos
        Client->>POI: GET /api/poi/photo?name=xxx
        POI->>XHS: get_photo_from_xhs(keyword)
        XHS->>XHS: Search for "xxx 风景" via the native API and get the first image URL from the first valid note
        XHS-->>POI: photo_url
        POI-->>Client: Image loaded successfully
    end
```

---

## Core Features and Workflow

### 1. Asynchronous polling to prevent gateway timeouts

The backend task scheduler was redesigned to prevent 504 Gateway Timeout errors when an LLM generates long responses.

* **`POST /api/trip/plan`** immediately returns a `task_id` and runs inference in the background via `asyncio.create_task`. This can take several minutes.
* **`GET /api/trip/status/{task_id}`** lets the frontend check progress every three seconds with a lightweight request, showing updates such as “🔍 Searching for attractions…” until the status becomes `completed`.

### 2. Multi-agent architecture (agentic workflow)

The coordinating agent uses the ReAct pattern to break down the user’s natural-language request into tasks.

1. **Extract attractions from Xiaohongshu.** Search for city guides and retrieve post text from SSR pages. The LLM extracts names, firsthand reviews, visit durations and advance booking requirements from long travel accounts. AMap POI search supplies precise coordinates.
2. **Weather lookup / Hotel search** — The backend queries map REST APIs for forecasts and hotels. The planning agent combines the results with attractions to build the itinerary.
3. **Route planning.** The coordinating agent combines all three sources, calculates distances between attractions and chooses the best visiting order to avoid backtracking.
4. **Photo search initiated by the frontend.** After planning, the frontend calls `/api/poi/photo` separately for each attraction. The backend searches recent Xiaohongshu posts by name and retrieves a direct link to the first photo through SSR to show the actual scenery.
5. **Result aggregation.** The final structured JSON includes a budget breakdown, daily itineraries, booking reminders and advice on pitfalls to avoid.

### 3. Data-driven component rendering

The frontend uses reactive variables to render components dynamically from JSON data.

* **AMap JS API 2.0** reads POI coordinates and draws lines and markers.
* **ECharts knowledge graph** turns the itinerary hierarchy into a network of relationships, laying the groundwork for a graph database.

---

## Quick Start and Deployment

### Prerequisites

* Python 3.10+
* Node.js 22+
* An LLM API key from a provider compatible with the OpenAI API is recommended. To generate guides faster, choose a Flash model that supports structured output. The model must reliably return valid JSON.
* Two AMap keys — a Web Service key for backend REST calls and a Web (JS API) key for frontend maps. AMap JS API 2.0 also requires a security code (JSCode). Set `VITE_AMAP_SECURITY_JS_CODE` in `.env` (the root `.env` for Docker). The build or frontend dev server replaces the placeholder in `index.html` automatically. Keep the actual key out of `index.html`. [AMap API](https://lbs.amap.com/)
* [Google Maps API key](https://developers.google.com/maps/apis-by-platform) — To use Google Maps, link a payment card and enable **Geocoding API, Places API (New), Directions API, Maps JavaScript API, Weather API** in Google Cloud Console.
* A Xiaohongshu cookie (copy it from the browser’s developer tools after signing in to [Xiaohongshu](https://www.xiaohongshu.com/) on the web).
* Install the `uv` package manager.

### Docker Deployment

Scroll through the itinerary overview with the mouse wheel. Xiaohongshu search ranks results using multiple preferences. Hover over the simplified knowledge graph for details. If the interactive map fails to load, TripStar tries a static route map. High-resolution PNG guides include a route map with markers for each day.

Install Docker and Compose v2. For image-only deployment, download `docker-compose.yaml` and `.env.example` into the same directory. To build from source, clone the repository. On first use, copy the template and fill in the root `.env`. Preserve existing settings.

```bash
cp .env.example .env
```

**Option 1 · Pull the Docker image from the registry**

The public image `ghcr.io/1sdv/tripstar:latest` supports anonymous pulls. Download the [Compose file](docker-compose.yaml) and [environment template](.env.example), then fill in `.env` as described above. Run the container on your computer, NAS or cloud host without installing Python or Node.js locally or compiling the source.

```bash
docker compose pull
docker compose up -d --no-build
```

**Option 2 · Build from source**

```bash
docker compose up -d --build --pull never
```

Open http://localhost:7860 in your browser. Check the service status at `/health` and view logs with `docker compose logs -f`.

#### Configuration and Upgrades

Set the following variables. The browser receives the AMap JS settings at startup, so restrict usage to approved domains. Google Maps is optional. `GOOGLE_MAPS_PROXY` applies only to backend Google services.

```env
TRIPSTAR_IMAGE=ghcr.io/1sdv/tripstar:latest
LLM_API_KEY=your_api_key
LLM_BASE_URL=https://your-openai-compatible-endpoint/v1
LLM_MODEL_ID=your_model
LLM_TIMEOUT=600
LLM_MAX_RETRIES=2
TRIP_PLANNER_TIMEOUT=680
GUNICORN_TIMEOUT=900
XHS_COOKIE="your_cookie"
VITE_AMAP_WEB_KEY=your_amap_web_service_key
VITE_AMAP_WEB_JS_KEY=your_amap_web_js_key
VITE_AMAP_SECURITY_JS_CODE=your_amap_security_js_code
GOOGLE_MAPS_API_KEY=
GOOGLE_MAPS_PROXY=
```

`LLM_MAX_RETRIES` sets the number of retries per SDK call. Set it to 0 to disable SDK retries. The planner may still retry once on timeout. After editing `.env`, run `docker compose up -d --force-recreate`.


### Local Development

#### 1. Start the backend

```bash
# Enter the backend directory
cd backend

# Install Node.js dependencies for the Xiaohongshu signing engine
npm install

# Create a virtual environment with uv
uv venv .venv

# Activate the virtual environment
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install project dependencies
uv pip install -r requirements.txt

# Copy the configuration file and fill in the API keys
cp .env.example .env
# [Required] LLM_API_KEY, LLM_BASE_URL, LLM_MODEL_ID (a Flash model with structured output is recommended for faster guide generation)
# [Required] VITE_AMAP_WEB_KEY (AMap Web Service key)
# [Required] XHS_COOKIE (cookie from a signed-in Xiaohongshu web session)
# [Optional] GOOGLE_MAPS_API_KEY, GOOGLE_MAPS_PROXY (for Google Maps support)
#         GOOGLE_MAPS_PROXY applies only to backend Google Maps services and does not affect the LLM, Xiaohongshu or AMap.

# Start FastAPI (uvicorn recommended)
uvicorn app.api.main:app --host 0.0.0.0 --port 8000 --reload
```

Once the API is running, open `http://localhost:8000/docs` to view the interactive documentation.

#### 2. Start the frontend

```bash
# Enter the frontend directory
cd frontend

# Install dependencies with npm (or pnpm/yarn)
npm install

# Copy the configuration file and fill in the keys
cp .env.example .env
# [Required] VITE_AMAP_WEB_JS_KEY must be a Web (JS API) key
# [Required] VITE_AMAP_SECURITY_JS_CODE is the Web (JS API) security code (JSCode)
# [Optional] VITE_API_BASE_URL defaults to http://localhost:8000 and can be empty for same-origin deployment

# Start the Vite development server
npm run dev
```



---

## Directory Structure and Code Guide

```text
TripStar/
├── backend/app/                      # Backend tasks, attraction search and itinerary planning
│   ├── api/routes/trip.py
│   ├── agents/trip_planner_agent.py
│   └── services/
│       ├── xhs_service.py
│       ├── xhs_parser.py
│       ├── llm_service.py
│       └── knowledge_graph_service.py
├── frontend/src/                     # Results page and PNG poster
│   ├── views/Result.vue
│   ├── components/TripPoster.vue
│   ├── services/api.ts
│   └── services/posterMap.ts
├── tripstar-skill/                   # Runtime Skill (PI-Desktop)
│   ├── manifest.json
│   ├── main.js
│   ├── skills/tripstar-trip-planner.md
│   ├── skills/references/
│   └── scripts/                      # Local startup and verification
├── .github/workflows/publish-image.yml  # Image testing and publishing
├── .env.example
├── Dockerfile
├── docker-compose.yaml
└── start.sh
```

For the [runtime Skill](tripstar-skill/README.md), see the [main guide](tripstar-skill/skills/tripstar-trip-planner.md) for configuration, startup and verification steps. `main.js` handles only the plugin lifecycle.

> Here are a few examples of TripStar in action. There’s plenty more to explore…

<img width="1600" height="799" alt="image" src="https://github.com/user-attachments/assets/20221707-c115-4da7-aa49-80eec772bc33" />
<img width="1598" height="801" alt="image" src="https://github.com/user-attachments/assets/1b4b745e-98f1-4868-a6dd-d32909077713" />
<img width="1649" height="805" alt="image" src="https://github.com/user-attachments/assets/fe775f15-7a1e-467e-a1c4-f97361e13d95" />
<img width="1599" height="823" alt="image" src="https://github.com/user-attachments/assets/a262a33d-4dbc-4f5a-b392-9b2d0ab66a31" />
<img width="1599" height="741" alt="image" src="https://github.com/user-attachments/assets/2c236df0-6ad2-44a0-8976-93d84ea14b1f" />
<img width="800" height="610" alt="image" src="https://github.com/user-attachments/assets/93f5d122-0710-4957-ad5d-ee0bffad5ff5" />




## Roadmap
- [x] ~~Integrate Xiaohongshu for higher-quality itineraries~~
- [x] ~~Source attraction photos from Xiaohongshu~~
- [x] ~~Add advance booking reminders for attractions~~
- [x] ~~Integrate Google Maps and switch automatically between map engines in China and abroad~~
- [x] ~~Localize model responses and add multilingual knowledge graph support~~
- [x] ~~Make past itineraries available through persistent task and backend storage~~
- [x] ~~Support HTTP/SOCKS5 proxies for access to Google services in China~~
- [x] ~~Redesign exported images, add a map and improve readability~~
- [x] ~~Support multi-city trips and improve the frontend~~
- [ ] Add links to Xiaohongshu posts and improve food recommendations
- [ ] Add driving time information



## Star History

<a href="https://www.star-history.com/?repos=1sdv%2Ftripstar&type=date&legend=bottom-right">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=1sdv/tripstar&type=date&theme=dark&legend=top-left" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/chart?repos=1sdv/tripstar&type=date&legend=top-left" />
   <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=1sdv/tripstar&type=date&legend=top-left" />
 </picture>
</a>


## Contributors

<a href="https://github.com/1sdv/TripStar/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=1sdv/TripStar" />
</a>


## 🙏 Acknowledgments
Thank you to the [linuxdo](https://linux.do/) community for the discussions, shared ideas and feedback that help us improve TripStar faster. You’re also welcome to join the group to share ideas and feedback.
<img width="431" height="411" alt="image" src="https://github.com/user-attachments/assets/118d46c0-a8e9-42fb-8110-c233fc4f6277" />
