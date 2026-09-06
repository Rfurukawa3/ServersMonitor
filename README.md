# ServersMonitor

LAN 内に複数の GPU サーバーがある環境で、それぞれのサーバの CPU/GPU 利用率や RAM 使用量などを一括でモニターできる web アプリ

## 構成

- master: web アプリを稼働するサーバ
  - frontend: Typescript + React + Vite
    - backend が保持する情報をユーザーに表示する
    - Nginx でバックエンドの API / MCP エンドポイントへリバースプロキシする
  - backend: Python + FastAPI + FastMCP
    - 一定間隔毎に worker の API を叩き、情報を取得・保持する
    - MCP (Model Context Protocol) の Streamable HTTP トランスポートで AI エージェント向けツールを提供する
- worker: 監視対象の GPU サーバ
  - Python + FastAPI
    - 情報取得用の API を提供する
      - info: CPU/GPU のスペックを取得
      - metrics: CPU/GPU/RAM の使用状況を取得

## 動作環境

- master
  - Ubuntu>=22.04
  - Python>=3.12
  - Node.js>=22.12
  - docker
- worker
  - Ubuntu>=22.04
  - Python>=3.12
  - NVIDIA GPU
    - 情報の取得に Python の nvidia-ml-py を使用する
  - docker

## 監視項目

- CPU 使用率 (%)
- GPU 使用率 (%)
- RAM 使用率 (Used/Total/%)
- VRAM 使用率 (Used/Total/%)

## 起動方法

### master

- master/backend/config.json に設定を記載する
  - workers: 監視対象の worker のリスト
  - interval: この秒数毎に worker の API を叩く
  - save_num: 保持する履歴数
    - master/backend/logs/{worker_name}.json に保存する

```json
{
  "workers": [
    {
      "name": "localhost",
      "url": "http://localhost:8125"
    }
  ],
  "interval": 30,
  "save_num": 300000
}
```

- 環境変数の設定
  - SRVMNT_FRONTEND_PORT: master/frontend のポート

```bash
cd master
echo "SRVMNT_FRONTEND_PORT=3025" > .env
```

- 以下のコマンドで master を起動する

```bash
docker compose up -d
```

- 起動後、ブラウザから `http://{IPアドレス}:{SRVMNT_FRONTEND_PORT}/ServersMonitor` にアクセスします（`http://{IPアドレス}:{SRVMNT_FRONTEND_PORT}/` にアクセスした場合は自動でリダイレクトされます）。


### worker

以下作業は全ての監視対象サーバで実施する

- 環境変数の設定
  - master/backend/config.json と整合するように SRVMNT_WORKER_PORT を指定する
  - GPU_NUM に GPU の数を指定する
    - 情報を取得できた GPU の数が GPU_NUM より少ない場合、コンテナが再起動される

```bash
cd worker
echo "SRVMNT_WORKER_PORT=8125" > .env
echo "GPU_NUM=1" >> .env
```

- 以下のコマンドで worker を起動する

```bash
docker compose up -d
```

## MCP (Model Context Protocol) 対応

ServersMonitor は MCP の Streamable HTTP トランスポートに対応しており、AI エージェント（Claude Desktop、Cline など）からサーバー監視情報にアクセスできます。

### エンドポイント

```
http://{IPアドレス}:{SRVMNT_FRONTEND_PORT}/ServersMonitor/mcp
```

### 提供ツール

| ツール名 | 説明 |
| --- | --- |
| `list_servers` | 監視対象サーバーの一覧（サーバー名・URL）を取得 |
| `get_servers_status` | サーバーの最新ステータス（オンライン/オフライン判定、最新メトリクス）を取得。`server_name` でサーバー指定が可能 |
| `get_server_history` | 特定サーバーのメトリクス履歴を取得。`metrics` で `cpu`, `memory`, `gpu`, `vram` の絞り込み、`limit`・`since`・`until` で件数・期間絞り込みが可能 |
| `get_servers_history` | 全サーバーのメトリクス履歴を一括取得。`metrics` で `cpu`, `memory`, `gpu`, `vram` の絞り込み、`limit`・`since`・`until` で件数・期間絞り込みが可能 |

### MCP クライアントの設定例

```json
{
  "mcpServers": {
    "servers-monitor": {
      "url": "http://{IPアドレス}:{SRVMNT_FRONTEND_PORT}/ServersMonitor/mcp"
    }
  }
}
```

## 画面

### サイドバー

- 監視対象のサーバー名が一覧表示されている。
  - デフォルトでは全サーバの情報が表示されるが、チェックボックスによって表示するサーバーを絞り込むことができる。

### メイン画面

- カード表示
  - 各サーバーの情報をカード表示する
  - カードの上部にはサーバー名と CPU/GPU のスペックを表示する
  - カードの下部には CPU/GPU/RAM の使用状況を表示する
    - 数値表示に加え、バーによる割合の可視化もされる
- グラフ表示
  - 使用率の履歴を折れ線グラフで表示する
  - CPU 使用率 (%), GPU 使用率 (%), RAM 使用率 (%), VRAM 使用率 (%) の 4 つのグラフが表示される
    - それぞれのグラフに表示対象になっている全てのサーバーの使用率の履歴が表示される
  - 表示期間を 1 時間、6 時間、12 時間、24 時間、7 日、30 日、全期間で選択可能
    - ただし、master/backend/config.json で設定されている save_num 以上の履歴は表示されない

## 開発規約

- Python
  - パッケージ管理には uv を使用する
  - lint/format には ruff を使用する
  - 単体テストには pytest を使用する
- Typescript
  - パッケージ管理には npm を使用する
  - lint/format には eslint + prettier を使用する
  - 単体テストには vitest を使用する
