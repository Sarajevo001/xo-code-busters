# XO-Code Busters デプロイ・運用手順書

## 現行手順（2026-12-11配置改訂、VPS適用前）

静的コンテンツ・登録講座・Caddy設定の更新は `cd /srv/GitHub/Sarajevo001/xo-code-busters` の後に `XO_DEPLOY_EXPECTED_SHA='<承認済み完全SHA>' bash deploy/deploy.sh` を実行する。承認・CIの判定は現行デプロイ手順を参照する。公開先は `deploy/projects.json`、公開対象は各講座の `deploy.json`、Caddy設定は `deploy/apply_caddy.py` が管理する。旧Caddyfileを直接コピーしない。2026-11-29以降、一般・管理者Expressの依存関係・systemd・再起動も共通窓口内の内部処理で実施する。2026-11-30のOS主体分離では既存一般系アカウントを維持し、管理系専用アカウントを不足時に作成する。DBの postgres はDB導入時に作成する。2026-11-30、一般系・管理系の実機分離・保護設定と公開HTTPS応答を確認し、今回の工程を完了した。詳細は [現行デプロイ手順](../../deploy/README.md) と [共通デプロイ](../../deploy/COMMON_DEPLOY.md) を参照。

現行のソース構成は一般系 `src/user/{public,server}`、管理系 `src/admin/{public,server}`、講座玄関 `src/demo/public`。VPSの新配置は未確認。以下の第1〜9節は初期構築・移行前の記録を含む。旧 `src/server` 等のパスや直接git pullは現行手順として使用しない。特にCaddy適用保留、共通機構未実装、旧コピー先に関する記述は当時の状態であり、現行の共通デプロイ手順として実行しない。

- 作成日：2026-10-17
- 対象：`https://sarajevo.jp`
- 運用方式：ローカルUbuntu → GitHub → Debian VPS（手動デプロイ）
- 本書の位置付け：今回の実施結果を反映した運用手順。未確認事項は明記する。

## 1. システム構成

```text
開発用Ubuntu / VSCode
  └─ git push → GitHub（main）
                    └─ VPS上で git pull --ff-only

インターネット
  └─ https://sarajevo.jp（443/TCP）
      └─ Caddy（TLS終端・リバースプロキシ）
          └─ http://127.0.0.1:3000
              └─ Express（Node.js、systemd管理）
                  ├─ Webページ・ゲームの配信
                  └─ API（例：GET /api/health）
```

| 項目 | 現在の設定・確認結果 |
|---|---|
| ドメイン | `sarajevo.jp`（`www`は運用対象外） |
| VPS | KAGOYA VPS、Debian 13.6（trixie） |
| Node.js | v24系。VPSで `/usr/bin/node` を確認 |
| Caddy | Debianパッケージ、v2.6.2（構築時確認） |
| Express | v5系（`src/server/package.json` は `^5.1.0` を指定） |
| GitHub | `https://github.com/Sarajevo001/xo-code-busters` |
| VPS配置先 | `/srv/GitHub/Sarajevo001/xo-code-busters` |
| アプリ起動ファイル | `/srv/GitHub/Sarajevo001/xo-code-busters/src/server/server.js` |
| アプリ待受 | `127.0.0.1:3000` |
| systemdサービス | `xo-code-busters.service` |
| アプリ実行ユーザー | `xo-code-busters`（ログインシェルなし） |
| デプロイ作業ユーザー | `debian` |

**責務の分離**：`debian`でSSHログインして更新・管理する。Expressは`debian`ではなく、systemdの`User=xo-code-busters`により専用権限で起動する。Caddyは独立したサービスとして稼働する。

## 2. Gitで管理する設定ファイル

```text
deploy/
├── caddy/
│   └── Caddyfile
└── systemd/
    └── xo-code-busters.service
```

### Caddy設定（現在の内容）

`deploy/caddy/Caddyfile`

```caddyfile
sarajevo.jp {
    reverse_proxy 127.0.0.1:3000
}
```

実際にCaddyが参照するファイルは `/etc/caddy/Caddyfile`。**現在のGit管理ファイルは稼働中の設定を完全には再現していないため、そのままコピーしてはならない。** VPSの現行設定にある `demo.sarajevo.jp` がGit管理ファイルに未反映である。設定の統合と照合が完了するまで、Caddy設定の適用は保留する（第5節参照）。

### systemd設定（現在の内容）

`deploy/systemd/xo-code-busters.service`

```ini
[Unit]
Description=XO-Code Busters Express Server
After=network.target

[Service]
Type=simple
User=xo-code-busters
Group=xo-code-busters
WorkingDirectory=/srv/GitHub/Sarajevo001/xo-code-busters/src/server
ExecStart=/usr/bin/node /srv/GitHub/Sarajevo001/xo-code-busters/src/server/server.js
Restart=on-failure
RestartSec=5
Environment=NODE_ENV=production
NoNewPrivileges=true

[Install]
WantedBy=multi-user.target
```

実際にsystemdが参照するファイルは`/etc/systemd/system/xo-code-busters.service`。Git管理ファイルからコピーして反映する。

## 3. 初期構築時に実施したこと（再構築用の要約）

1. ムームードメインで` sarajevo.jp `のAレコードをVPSのグローバルIPに設定し、`dig sarajevo.jp A +short`で名前解決を確認した。
2. VPSにNode.jsおよびCaddyを用意した。Caddyをsystemdで有効化した。
3. GitHubのリポジトリを`/srv/GitHub/Sarajevo001/xo-code-busters`へ配置した。
4. `deploy/caddy/Caddyfile`を`/etc/caddy/Caddyfile`へ配置し、Caddyをreloadした。
5. CaddyがLet's Encryptの証明書を取得し、HTTPSが利用可能になった。
6. Express専用のシステムユーザーを作成した。
7. `deploy/systemd/xo-code-busters.service`をsystemdへ登録し、サービスを起動・有効化した。
8. ローカルAPI、HTTPS経由のAPI、トップページ、ゲーム画面を確認した。

**専用ユーザー作成（初回のみ）**

```bash
sudo useradd --system --no-create-home --shell /usr/sbin/nologin xo-code-busters
id xo-code-busters
```

**Caddy設定の登録（初期構築時の実績・現時点では再実行禁止）**

初期構築ではGit管理ファイルをVPSへ配置したが、現在はVPS側に `demo.sarajevo.jp` の設定が追加されている。**当時のコピー操作を現在の手順として再実行しないこと。** 現行VPS設定を確認してGitHub側に統合するまでは、Caddyfileの上書きとreloadを実施しない。適用時の判断条件は第5節を参照する。

**Expressサービス登録（初回のみ）**

```bash
sudo systemd-analyze verify /srv/GitHub/Sarajevo001/xo-code-busters/deploy/systemd/xo-code-busters.service
sudo cp /srv/GitHub/Sarajevo001/xo-code-busters/deploy/systemd/xo-code-busters.service /etc/systemd/system/xo-code-busters.service
sudo systemctl daemon-reload
sudo systemctl enable --now xo-code-busters
```

> 初期構築でのパッケージ導入手順・DNS管理画面の詳細操作は本書では再現していない。再構築時には各環境の現行設定を確認する。

## 4. 通常のデプロイ手順（アプリケーション更新）

### 4.1 ローカルUbuntu

開発・テストを行い、対象ファイルを確認してコミット・pushする。

```bash
cd ~/develop/xo-code-busters
git status
git add <更新対象のファイル>
git commit -m "<変更内容>"
git push origin main
```

`git add .`による意図しないファイルの登録に注意する。特に依存関係の管理ファイルは登録方針を確認すること。

### 4.2 Debian VPS

```bash
cd /srv/GitHub/Sarajevo001/xo-code-busters
git status
git pull --ff-only
```

`--ff-only`はFast-Forwardで更新できる場合だけ反映し、VPS側で履歴が分岐していた場合にはマージせず停止する。

**サーバー側コードや依存関係が変更された場合**は、必要に応じて依存関係を更新し、Expressを再起動する。

```bash
cd /srv/GitHub/Sarajevo001/xo-code-busters/src/server
# package-lock.jsonが適切に管理されている場合：
# npm ci --omit=dev
sudo systemctl restart xo-code-busters
systemctl status xo-code-busters --no-pager
```

**注意**：`src/server/package-lock.json`は現在Git追跡されています。依存関係更新時はロックファイルと実行環境を確認し、再現可能なインストール方法を選択します。

HTML・クライアントJavaScriptなど静的ファイルのみの更新で、Expressが毎回ファイルを読み出す構成なら、通常はExpress再起動不要。ただしサーバーコードや起動時に読み込む設定を変更した場合は再起動する。

### 4.3 動作確認

```bash
curl -i http://127.0.0.1:3000/api/health
curl -i https://sarajevo.jp/api/health
```

両方ともHTTP 200と`{"status":"ok"}`を期待する。ブラウザでは以下を確認する。

- `https://sarajevo.jp/`：トップページと`Server status: ok`
- `https://sarajevo.jp/apps/bird-shoot/`：タイトル画面、ゲーム開始、ゲーム進行

APIのPOSTなど、更新内容に応じた個別機能の動作確認を追加する。

## 5. インフラ設定を変更した場合

### Caddyfile変更時（現時点では適用保留）

**禁止事項：Git管理の `deploy/caddy/Caddyfile` を、稼働中の `/etc/caddy/Caddyfile` へ無条件に `cp` してはならない。** Git管理ファイルは `sarajevo.jp` のみを含み、2026-11-16のVPS確認記録にある `demo.sarajevo.jp` の設定が欠けている。構文検証に成功しても、既存サイトを維持できるとは限らない。

適用を再開する前に、次を満たすこと。

1. VPSの `/etc/caddy/Caddyfile` と、その設定から読み込まれるファイルを確認し、現行設定を退避する。
2. 稼働中の全サイト定義（少なくとも `sarajevo.jp` と `demo.sarajevo.jp`）を保持した統合案をXOのGitHub側に反映し、差分を確認する。
3. 統合後の設定を `caddy validate` で検証し、既存の公開先・ルーティング・必要な権限を確認する。
4. 検証済み設定の適用を明示的に判断してから、VPS側へ反映してCaddyをreloadする。反映後は両サイトの公開動作を確認する。失敗・判定不能の場合は追加変更を停止し、退避した設定を用いて復旧を判断する。

**上記の統合作業と適用方法は後続工程で確定する。現時点では実行用の上書きコマンドを提示しない。** GitHubへのコミットや `git pull` だけではVPSのCaddy設定は変更されない。

### systemdサービス定義変更時

```bash
cd /srv/GitHub/Sarajevo001/xo-code-busters
git pull --ff-only
sudo systemd-analyze verify deploy/systemd/xo-code-busters.service
sudo cp deploy/systemd/xo-code-busters.service /etc/systemd/system/xo-code-busters.service
sudo systemctl daemon-reload
sudo systemctl restart xo-code-busters
systemctl status xo-code-busters --no-pager
```

`daemon-reload`はサービス定義の再読込。実行中のExpressに新しい定義を適用するため、ここでは`restart`も行う。

## 6. 状態確認・障害調査

```bash
# Expressの状態
systemctl status xo-code-busters --no-pager

# Expressの直近ログ
sudo journalctl -u xo-code-busters -n 100 --no-pager

# Caddyの状態・ログ
systemctl status caddy --no-pager
sudo journalctl -u caddy -n 100 --no-pager

# 3000番ポートの待受確認
sudo ss -ltnp | grep ':3000'

# ローカルAPIと公開APIを切り分ける
curl -i http://127.0.0.1:3000/api/health
curl -i https://sarajevo.jp/api/health
```

| 現象 | 優先確認箇所 |
|---|---|
| ローカルAPIも失敗 | Expressサービス、Node.jsログ、ポート、ファイル権限 |
| ローカルAPI成功・HTTPS側失敗 | Caddyサービス、Caddyfile、DNS・TLS・リバースプロキシ |
| トップページ成功・一部機能失敗 | ブラウザ開発者ツール、該当API、静的ファイルのパス |
| `git pull --ff-only`失敗 | `git status`とブランチ履歴を確認。安易にmerge/resetしない |

## 7. 検証実績（2026-10-17、2026-11-14追記）

**確認済み**

- DNS Aレコードの名前解決
- Caddyの設定検証・reload、Let's Encrypt証明書取得
- systemdサービスの`enabled`・`active (running)`
- `GET http://127.0.0.1:3000/api/health`：HTTP 200、`{"status":"ok"}`
- `GET https://sarajevo.jp/api/health`：HTTP/2 200、`{"status":"ok"}`
- 公開トップページ表示、画面上の`Server status: ok`
- 公開ゲームのSTART → GAME → CLEAR遷移（クリア時スコア3000の画面を確認）

**未確認または今回の記録にないもの**

- OS再起動後の実際の自動復旧試験（自動起動設定`enabled`自体は確認済み）
- トップページの名前送信POSTの公開環境での再確認
- ゲームのGAME OVER遷移
- 本番環境での依存関係再インストール手順の確定
- セキュリティ監査、負荷試験、バックアップ・復旧試験

**2026-11-14の追加確認**：VPSのGit作業ツリーは `/srv/GitHub/Sarajevo001/xo-code-busters`。Expressサービスは稼働し、ローカル・公開双方の `/api/health` がHTTP 200と `{"status":"ok"}` を返した。XOトップページ、Bird Shootのゲーム進行、Drawingの描画を画面で確認した。Drawingの端末間接続は未確認。依存関係のインストール時にnpm auditでmoderate 1件・high 1件の警告が出ており、修正・再評価は未実施。

**設定の再適用に関する注意**：GitHub管理のsystemd定義とVPSで実際に稼働しているユニットの内容が一致することを、反映前に確認する。ファイルのGit更新だけではVPS上のユニットは変わらない。

## 8. 今後の運用上の注意

- GitHubを正本とし、VPS上でソースを直接編集しない。
- Caddyfileとsystemdサービス定義はGitHubを正本として管理する。ただしCaddyfileは現行VPS設定との統合が未完了のため、**Git管理ファイルを直接上書き適用しない**。systemd定義も適用前に稼働中の内容と差分を確認する。
- VPS上での更新には、静的ファイル変更・サーバー変更・インフラ設定変更の区別を付ける。
- 別サイトを追加する場合、静的ファイル公開ならExpressの待受ポート・systemdサービス・専用実行ユーザーの追加は必須ではない。動的アプリを追加する場合の実行方式は別途設計判断する。SSHログインユーザーをサイトごとに切り替える必要はない。
- 今回の手順は手動運用を前提とする。CI/CDや無停止デプロイは現時点の必須要件に含めない。

## 9. 複数プロジェクトの公開方式（設計方針・未実装）

設計判断の正本は [複数プロジェクトの公開・デプロイ責務に関する設計判断](../decisions/content-deployment-architecture-2026-11-16.md) を参照。

- XO-Code Bustersは共通公開基盤、Caddy、デプロイ方式を管理する。RPGやプレゼン工房の各講座は、各リポジトリで公開対象と公開形式を宣言する。
- XO側は各リポジトリルートの `deploy.json`（JSON形式）を共通インターフェースとして読み取る。講座ごとに固有のデプロイ処理を追加しない。
- 今回の講座は静的ファイルのみ。静的公開ではクローン内の公開専用ディレクトリを直接参照し、別の公開ディレクトリへのファイルコピーを廃止する。
- `deploy.json` の基本項目は `schemaVersion: 1`、`publish.type: static`、`publish.directory`（リポジトリルートからの相対パス）。公開URLやVPS上の絶対パスは記載しない。公開URL・ドメインとVPS配置先はXO側が管理する。
- 将来の動的アプリ対応、JSON Schema詳細、XO側のURL割当設定形式は未決定。ここで示す方針は実装済み仕様ではない。

### 2026-11-16時点のRPG公開状態と未完了作業

VPSのCaddy設定展開結果では `demo.sarajevo.jp` のルートは `/var/www/demo`。公開先 `/var/www/demo/oop-rpg-workshop` は独立した実ディレクトリであり、Gitクローン内の公開専用ディレクトリを直接参照する構成にはなっていない。クローン先 `/srv/GitHub/Sarajevo001/oop-rpg-workshop` は既存の移行作業記録によるものである。

GitHubで管理する `deploy/caddy/Caddyfile` は現時点で `sarajevo.jp` のみを記述しており、稼働中の `demo.sarajevo.jp` 設定を反映できていない。**この差分は後続作業で解消する。** この文書の更新だけでVPSのCaddy設定や公開先は変更されない。

既存の本書第1〜8節はXO自身の構築・運用実績と現行手順を記録している。複数プロジェクトの共通デプロイ手順として読み替えないこと。
