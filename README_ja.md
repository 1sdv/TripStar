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

# TripStar（旅途星辰）– AI 旅行エージェント
**HelloAgents を基盤に、複数のエージェントが連携して旅程を作る旅行計画プラットフォーム**
</div>



> [!IMPORTANT]
>
> ローカル環境にデプロイすると、すぐに TripStar を試せます。すべての機能を利用するには、必要な API キーを設定してください。
> 旅行計画、観光スポットの地図、予算の内訳、日別の旅程（概要、移動手段、おすすめの宿泊先、観光スポットの住所・所要時間・紹介・予約案内、食事の予定）を確認できます。天気情報や知識グラフの表示、旅に寄り添う AI との対話も楽しめます。

## プロジェクト概要

**旅途星辰（TripStar）** は、HelloAgents フレームワークを基盤とする AI 旅行計画アプリです。複数のエージェントが協力し、旅行の計画で情報が多すぎて迷ったり、選択を繰り返して疲れたりする負担を軽減します。

従来の旅行ガイドサイトとは異なり、TripStar は **大規模言語モデル（LLM）** と **マルチエージェントによる連携** を組み合わせています。経験豊富な旅行コンシェルジュのように、移動手段、宿泊スタイル、旅の目的、特別な要望などを考慮します。旅行情報の検索、現地の天気の確認、ホテルの選定、観光ルートの最適化を自動で行い、**短時間で旅行ガイドを作成します**。

### 主な特長

* **小紅書（Xiaohongshu）との連携** — 小紅書に投稿された旅行者の体験記を LLM が読み解き、おすすめの観光スポットや訪問時の注意点をまとめます。写真もリアルタイムで検索し、旅行者が現地で撮影した最新の風景を表示します。
* **事前予約の案内** — 故宮や陝西歴史博物館など、小紅書の旅行記で事前予約が必要とされるスポットを見つけ、予約の注意点や窓口を旅程カードに目立つ形で表示します。現地で入場できない事態を防げます。
* **多言語対応** — Vue I18n を組み込み、LLM のプロンプトと知識グラフのラベルも選択した言語に合わせます。画面と AI チャットは中国語・英語・日本語を自由に切り替えられ、生成した旅行計画も選択した言語に自動翻訳されます。
* **2 種類の対話型地図** — **Google Maps** と **高徳地図（AMap）** の切り替えと自動フォールバックに対応しています。中国国外では Google Maps を使い、中国国内では高徳地図に切り替えます。独自の配色の地図に実際の緯度・経度を使って出発地、観光スポット、目的地を結ぶルートを描き、位置関係をひと目で確認できます。
* **予算の内訳** — 入場料、食費、宿泊費、交通費などを自動集計し、旅行予算を把握しやすい一覧で表示します。
* **地図サービスと旅程作成** — バックエンドが地図の REST API で天気とホテルを検索し、計画エージェントが観光スポットの情報と合わせて旅程を作成します。
* **知識グラフの可視化** — 生成した旅程をリアルタイムで関係図に変換し、都市、日程、訪問先、予算のつながりを示します。
* **旅に寄り添う AI チャット** — レポートの生成後、左下のチャットウィンドウから質問できます。AI は旅程全体を把握しているため、入場料や自分に合った観光地かどうかなど、気になる点をいつでも聞けます。
* **複数都市の旅行計画** — 都市を追加して滞在日数を設定すると、旅行全体の日数を自動計算します。都市間の移動日には交通手段を提案し、都市間交通費は予算に別枠で計上します。天気は都市ごとに表示し、知識グラフでは全都市を結ぶルートを確認できます。
* **ユーザーの好みを記憶** — ユーザーごとに旅行の好みを重み付きで保存し、時間の経過による重みの減衰と上位 K 件の検索に対応します。有効にすると旅程の生成後に一貫した好みを抽出し、スコアを付けて保存します。次回は重みの大きい好みをエージェントのプロンプトに加え、普段の旅のスタイルに合った提案を行います。
* **ダークテーマのグラスモーフィズム** — ガラスのような透明感を取り入れたダークな画面デザインで、上質な没入感を演出します。
---
> たとえば中国の西安へ旅行する場合、目的地、日付、好みを入力して旅程の生成を待つだけです。徒歩や車で観光スポットを巡るルートがひと目でわかります。
<img width="1236" height="545" alt="image" src="https://github.com/user-attachments/assets/f99c6d23-d0ac-447f-a683-b2133f918159" />
<img width="1243" height="538" alt="image" src="https://github.com/user-attachments/assets/fc31d735-66be-4c5c-b266-5f4806241bea" />



## システム構成

TripStar はフロントエンドとバックエンドを分離し、Vue による操作画面、FastAPI によるバックエンドサービス、LLM とエージェントによる推論の 3 層で構成されています。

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

    Client->>Route: POST /api/trip/plan（都市、日数、好み）
    Route-->>Client: task_id と ws_url を返す
    Route->>Planner: 非同期タスク _run_trip_planning(request) を開始
    Client->>Route: WebSocket で /ws/{task_id} を購読
    Note right of Route: WebSocket で processing/progress をリアルタイム配信

    rect rgb(240, 248, 255)
        Note over Planner, LLM: 並行処理（asyncio.gather で最適化）

        par [1/3] 小紅書のネイティブ API で観光スポットを抽出
            Planner->>XHS: search_xhs_attractions(city, keywords, lang)
            XHS->>XHS: XhsNativeClient の署名付きリクエストで直接接続、失敗時は SSR から取得
            XHS->>LLM: 旅行記の本文を渡し、観光スポットを JSON 配列で抽出するよう指示
            LLM-->>XHS: [{"name": "故宮", "duration": 120, ...}]

            loop 抽出した各スポットの座標を取得
                XHS->>Maps: geocode_unified(name, city)
                Note right of Maps: Google のジオコーディングを優先し、失敗時は高徳 REST を使用
                Maps-->>XHS: 経緯度 {longitude, latitude}
            end
            XHS-->>Planner: 小紅書の観光スポット候補をテキストにまとめる

        and [2/3] 天気の取得
            Planner->>Maps: _query_map(city)
            Note right of Maps: Google Weather API / AMap REST
            Maps-->>Planner: 天気予報を返す
            Note right of Planner: Google API が失敗した場合は高徳の天気 REST API に自動切り替え

        and [3/3] ホテル検索
            Planner->>Maps: _query_map(city, accommodation)
            Note right of Maps: Google Places API / AMap REST
            Maps-->>Planner: ホテル一覧を返す
        end
    end

    rect rgb(255, 240, 245)
        Note over Planner, LLM: 順次集約して最終的な旅行計画を作成
        Planner->>LLM: 観光スポット、天気、ホテルの情報を最終計画用のプロンプトに統合
        LLM-->>Planner: 【高リスク】旅程や予算などを含む複雑な入れ子構造の JSON 文字列を返す

        Planner->>Planner: _parse_response() でエラーを補正しながら解析
        Note right of Planner: 1. 不要な文字を除去<br>2. 未エスケープの引用符を修正<br>3. 途切れた出力の閉じ括弧を補完<br>4. 強制抽出<br>5. すべて失敗したら LLM に修復を依頼
    end

    Planner->>KG: build_knowledge_graph(trip_plan, lang)
    Note right of KG: 都市、日程、観光スポット、予算、アドバイスのノードとエッジを抽出し、ラベルを翻訳
    KG-->>Planner: graph_data (nodes, edges, categories)

    Planner-->>Route: 完全な TripPlanResponse を返す
    Route->>Route: _update_task_state(status="completed") でディスクに保存
    Route-->>Client: WebSocket で成功結果を配信（旅程 JSON とグラフ構造）

    rect rgb(240, 255, 240)
        Note over Client, XHS: フロントエンドで観光スポットの写真を非同期に遅延読み込み
        Client->>POI: GET /api/poi/photo?name=xxx
        POI->>XHS: get_photo_from_xhs(keyword)
        XHS->>XHS: ネイティブ API で「xxx 风景」を検索し、最初の有効な投稿の先頭画像の URL を取得
        XHS-->>POI: photo_url
        POI-->>Client: 画像の読み込み完了
    end
```

---

## 主な機能とワークフロー

### 1. 非同期ポーリングによるゲートウェイタイムアウトの防止

LLM が長文を生成する際に発生しやすい 504 Gateway Timeout を防ぐため、バックエンドのタスクスケジューリングを見直しました。

* **`POST /api/trip/plan`** は直ちに `task_id` を返し、数分かかる推論を `asyncio.create_task` でバックグラウンド実行します。
* **`GET /api/trip/status/{task_id}`** にフロントエンドから 3 秒ごとに軽量なリクエストを送り、状態が `completed` になるまで「🔍 観光スポットを検索中…」などの進捗を表示します。

### 2. マルチエージェント構成（エージェントのワークフロー）

統括エージェントはユーザーの自然言語による指示を受け取り、ReAct パターンに沿ってタスクに分解します。

1. **小紅書から観光スポットを抽出** — 都市の旅行ガイドを検索し、SSR ページから投稿本文を取得します。LLM が長い旅行記からスポット名、実際の感想、所要時間、事前予約の要否を抽出して構造化し、高徳の POI 検索で正確な座標を補います。
2. **天気の取得 / ホテル検索** — バックエンドが地図の REST API で天気とホテルを検索し、計画エージェントが観光スポットの情報と合わせて旅程を作成します。
3. **ルートの作成** — 統括エージェントが 3 種類の情報をまとめ、各スポット間の距離を計算し、引き返しが少なくなるよう訪問順を最適化します。
4. **フロントエンドからの写真検索** — 旅程の生成後、スポット名ごとに `/api/poi/photo` を呼び出します。バックエンドが小紅書の最新の投稿を名前で検索し、SSR から先頭画像の直リンクを取得して現地の風景写真を表示します。
5. **結果の集約** — 予算の内訳、日別の旅程、予約案内、注意点などを構造化した JSON として出力します。

### 3. データに基づくコンポーネントの動的描画

フロントエンドはリアクティブ変数で JSON データを読み取り、画面を動的に描画します。

* **高徳地図 JS API 2.0 コンポーネント** — POI の緯度・経度を読み取り、線とマーカーを描きます。
* **ECharts 知識グラフコンポーネント** — ツリー状の旅程を関係ネットワークに変換し、グラフデータベースの基礎を作ります。

---

## デプロイと起動のクイックガイド

### 環境の準備

* Python 3.10+
* Node.js 22+
* LLM の API キー（OpenAI 互換のサービスを推奨）。旅行ガイドの生成時間を短縮するには、構造化出力に対応した Flash シリーズのモデルをおすすめします。正しい JSON を安定して返せるモデルが必要です。
* 高徳地図のキーが 2 種類必要です。バックエンドの REST 用には Web サービスキー、フロントエンドの地図描画用には Web（JS API）キーを使います。AMap JS API 2.0 のセキュリティコード（JSCode）も必須です。`.env`（Docker ではルートの `.env`）の `VITE_AMAP_SECURITY_JS_CODE` に設定してください。ビルド時またはフロントエンド開発サーバーの起動時に `index.html` のプレースホルダーが自動で置き換わるため、実際のキーを `index.html` に直接書き込まないでください。[高徳地図 API](https://lbs.amap.com/)
* [Google Maps API キー](https://developers.google.com/maps/apis-by-platform) — Google Maps を使う場合は、Google Cloud コンソールで **Geocoding API, Places API (New), Directions API, Maps JavaScript API, Weather API** を有効にし、支払い用のカードを登録してください。
* 小紅書の Cookie（[小紅書](https://www.xiaohongshu.com/) の Web 版にログイン後、ブラウザーの開発者ツールからコピー）。
* パッケージマネージャー `uv` をインストールします。

### Docker でのデプロイ

行程概要はマウスホイールで切り替えられます。小紅書の検索結果は複数の好みに基づいて並べ替えます。シンプルな知識グラフにカーソルを合わせると詳細が表示されます。対話型地図を読み込めない場合は静的なルート地図の表示を試みます。高解像度 PNG の旅行ガイドには日別のマーカー付き地図が含まれます。

Docker と Compose v2 をインストールします。イメージだけを使う場合は `docker-compose.yaml` と `.env.example` を同じディレクトリにダウンロードします。ソースからビルドする場合はリポジトリをクローンします。初回のみテンプレートをコピーしてルートの `.env` を編集し、既存の設定は残してください。

```bash
cp .env.example .env
```

**方法 1 · オンラインで Docker イメージを取得**

公開イメージ `ghcr.io/1sdv/tripstar:latest` はログインせずに取得できます。[Compose ファイル](docker-compose.yaml) と[環境変数テンプレート](.env.example) をダウンロードし、前述の手順で `.env` を設定します。PC、NAS、クラウドホストでコンテナを実行でき、ローカルでの Python や Node.js のインストール、ソースのコンパイルは不要です。

```bash
docker compose pull
docker compose up -d --no-build
```

**方法 2 · ソースからビルド**

```bash
docker compose up -d --build --pull never
```

http://localhost:7860 を開きます。稼働状態は `/health`、ログは `docker compose logs -f` で確認できます。

#### 設定とアップグレード

以下の変数を設定します。起動時に高徳地図の JS 設定がブラウザーに送られるため、利用可能なドメインを制限してください。Google Maps は任意です。`GOOGLE_MAPS_PROXY` はバックエンドの Google サービスにのみ適用されます。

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

`LLM_MAX_RETRIES` は SDK 呼び出しごとの再試行回数です。0 にすると無効になります。プランナーはタイムアウト時にもう一度試行する場合があります。`.env` の変更後は `docker compose up -d --force-recreate` を実行してください。


### ローカル開発

#### 1. バックエンドの起動

```bash
# バックエンドのディレクトリに移動
cd backend

# 小紅書の署名エンジン用の Node.js 依存パッケージをインストール
npm install

# uv で仮想環境を作成
uv venv .venv

# 仮想環境を有効化
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# プロジェクトの依存パッケージをインストール
uv pip install -r requirements.txt

# 設定ファイルをコピーし、各 API キーを入力
cp .env.example .env
# [必須] LLM_API_KEY, LLM_BASE_URL, LLM_MODEL_ID（生成時間の短縮には構造化出力対応の Flash シリーズを推奨）
# [必須] VITE_AMAP_WEB_KEY（高徳地図の Web サービスキー）
# [必須] XHS_COOKIE（小紅書の Web 版にログインした後の Cookie）
# [任意] GOOGLE_MAPS_API_KEY, GOOGLE_MAPS_PROXY（Google Maps を利用する場合）
#         GOOGLE_MAPS_PROXY はバックエンドの Google Maps サービス専用で、LLM、小紅書、高徳地図には影響しません。

# FastAPI を起動（uvicorn 推奨）
uvicorn app.api.main:app --host 0.0.0.0 --port 8000 --reload
```

API の起動後、`http://localhost:8000/docs` で対話型ドキュメントを確認できます。

#### 2. フロントエンドの起動

```bash
# フロントエンドのディレクトリに移動
cd frontend

# npm（または pnpm/yarn）で依存パッケージをインストール
npm install

# 設定ファイルをコピーし、各キーを入力
cp .env.example .env
# [必須] VITE_AMAP_WEB_JS_KEY には Web（JS API）キーを指定
# [必須] VITE_AMAP_SECURITY_JS_CODE には Web（JS API）のセキュリティコード JSCode を指定
# [任意] VITE_API_BASE_URL の既定値は http://localhost:8000 です。同一オリジンで配信する場合は空欄でも可

# Vite 開発サーバーを起動
npm run dev
```



---

## ディレクトリ構成と主要コードの解説

```text
TripStar/
├── backend/app/                      # バックエンドタスク、観光スポット検索、旅程作成
│   ├── api/routes/trip.py
│   ├── agents/trip_planner_agent.py
│   └── services/
│       ├── xhs_service.py
│       ├── xhs_parser.py
│       ├── llm_service.py
│       └── knowledge_graph_service.py
├── frontend/src/                     # 結果画面と PNG ポスター
│   ├── views/Result.vue
│   ├── components/TripPoster.vue
│   ├── services/api.ts
│   └── services/posterMap.ts
├── tripstar-skill/                   # 実行用 Skill（PI-Desktop）
│   ├── manifest.json
│   ├── main.js
│   ├── skills/tripstar-trip-planner.md
│   ├── skills/references/
│   └── scripts/                      # ローカル起動と動作確認
├── .github/workflows/publish-image.yml  # イメージのテストと公開
├── .env.example
├── Dockerfile
├── docker-compose.yaml
└── start.sh
```

[実行用 Skill](tripstar-skill/README.md) の設定、起動、動作確認の手順は[メインガイド](tripstar-skill/skills/tripstar-trip-planner.md)をご覧ください。`main.js` はプラグインのライフサイクルのみを管理します。

> 実行結果の一部をご紹介します。ほかにもさまざまな機能をお試しください。

<img width="1600" height="799" alt="image" src="https://github.com/user-attachments/assets/20221707-c115-4da7-aa49-80eec772bc33" />
<img width="1598" height="801" alt="image" src="https://github.com/user-attachments/assets/1b4b745e-98f1-4868-a6dd-d32909077713" />
<img width="1649" height="805" alt="image" src="https://github.com/user-attachments/assets/fe775f15-7a1e-467e-a1c4-f97361e13d95" />
<img width="1599" height="823" alt="image" src="https://github.com/user-attachments/assets/a262a33d-4dbc-4f5a-b392-9b2d0ab66a31" />
<img width="1599" height="741" alt="image" src="https://github.com/user-attachments/assets/2c236df0-6ad2-44a0-8976-93d84ea14b1f" />
<img width="800" height="610" alt="image" src="https://github.com/user-attachments/assets/93f5d122-0710-4957-ad5d-ee0bffad5ff5" />




## 今後の改善予定
- [x] ~~小紅書との連携で旅程の質を向上~~
- [x] ~~観光スポットの写真を小紅書から取得~~
- [x] ~~観光スポットの事前予約案内を追加~~
- [x] ~~Google Maps を導入し、中国国内外で 2 種類の地図エンジンを自動切り替え~~
- [x] ~~モデルの応答と知識グラフを多言語化~~
- [x] ~~タスクとバックエンドのデータを永続化し、過去の旅行計画を閲覧可能に~~
- [x] ~~中国国内で Google サービスを利用できるよう HTTP/SOCKS5 プロキシ設定に対応~~
- [x] ~~出力画像のデザインを見直し、地図を追加して読みやすさを改善~~
- [x] ~~複数都市の旅行に対応し、フロントエンドを改善~~
- [ ] 小紅書の投稿へのリンクを追加し、グルメのおすすめを充実
- [ ] 車での所要時間を追加



## Star History

<a href="https://www.star-history.com/?repos=1sdv%2Ftripstar&type=date&legend=bottom-right">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=1sdv/tripstar&type=date&theme=dark&legend=top-left" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/chart?repos=1sdv/tripstar&type=date&legend=top-left" />
   <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=1sdv/tripstar&type=date&legend=top-left" />
 </picture>
</a>


## コントリビューター

<a href="https://github.com/1sdv/TripStar/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=1sdv/TripStar" />
</a>


## 🙏 謝辞
[linuxdo](https://linux.do/) コミュニティの皆さまの交流、情報共有、フィードバックのおかげで、TripStar の改善をより速く進められています。ありがとうございます。グループへのご参加やご意見もお待ちしています。
<img width="431" height="411" alt="image" src="https://github.com/user-attachments/assets/118d46c0-a8e9-42fb-8110-c233fc4f6277" />
