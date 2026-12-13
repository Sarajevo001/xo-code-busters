# XO-Code Busters デプロイ・運用手順書

最終更新：2026-12-13

## 1. 現行手順の正本

通常配備・承認・CI判定・初回配置移行・結果確認は [現行デプロイ手順](../../deploy/README.md) に従う。直接Git Pull、旧Caddyfileのコピー、個別systemd更新を通常配備として行わない。共通窓口は一般・管理者Expressと登録静的アプリ、Caddyを更新する。新配置はGitHub反映済み、VPS適用未確認。DBはPostgreSQL採用済み、未導入。

## 2. 構成

| 系統 | 公開先 | GitHub上の配置・待受 |
|---|---|---|
| 一般 | sarajevo.jp | src/user/public、src/user/server、127.0.0.1:3000 |
| 管理 | admin.sarajevo.jp | src/admin/public、src/admin/server、127.0.0.1:3001 |
| 講座玄関 | demo.sarajevo.jp の / | src/demo/public |
| 登録静的アプリ | deploy/projects.json | 各リポジトリの deploy.json |

VPSはKAGOYA Debian、配置先は /srv/GitHub/Sarajevo001/xo-code-busters、配備操作者は通常debian。一般・管理サービスはそれぞれ専用OS主体 xo-code-busters、xo-code-busters-admin を使用する。systemd定義は [deploy/systemd](../../deploy/systemd)、Caddy設定は deploy/apply_caddy.py により生成する。実際の設定先は /etc/caddy/Caddyfile。詳細は[構成設計](../specification/user-management-architecture.md)を参照。

## 3. 状態確認・障害調査

```bash
systemctl status xo-code-busters xo-code-busters-admin caddy --no-pager
sudo journalctl -u xo-code-busters -u xo-code-busters-admin -u caddy -n 100 --no-pager
sudo ss -ltnp
curl -i http://127.0.0.1:3000/api/health
curl -i http://127.0.0.1:3001/api/health
curl -i https://sarajevo.jp/api/health
curl -i https://admin.sarajevo.jp/api/health
```

ローカル失敗はサービス・ログ・待受・権限、公開側のみ失敗はCaddy・DNS・TLS・経路を調査する。配備失敗時は現行デプロイ手順の停止・復旧条件に従う。

## 4. 過去の構築・検証記録

以下は当時の実績であり、現行状態の保証ではない。旧手順・初期構築の詳細は [2026-12-13整理前の記録](https://github.com/Sarajevo001/xo-code-busters/blob/f799c0100fedeb14e428ccd753b923648bc09c10/docs/operation/deployment-guide.md) を参照する。最新の配備証跡は現行デプロイ手順を参照する。

### 検証実績（2026-10-17、2026-11-14追記）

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


