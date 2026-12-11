# ユーザー管理モック確認手順

2026-11-29決定方針。認証・DB・実管理APIなし。実際の認証情報は入力しない。一般・管理者の独立Expressを使用し、SSH転送は不要。

## VPS反映（承認後）

[現行デプロイ手順](../../deploy/README.md) に従って対象SHAを検証・承認した上で共通デプロイを一度実行する。Git同期、講座更新、一般・管理者Expressの独立した更新処理、Caddy適用の順に実行する。DNSの admin.sarajevo.jp がVPSを指すこと、sudo権限を事前確認する。

```bash
cd /srv/GitHub/Sarajevo001/xo-code-busters
XO_DEPLOY_EXPECTED_SHA='<承認済み完全SHA>' bash deploy/deploy.sh
```

共通デプロイは追跡ファイルを上書きする。全工程は原子的ではない。Expressのローカル確認成功後にCaddyを適用する。個別デプロイの外部コマンドは未提供。異常時は追加操作を止め、ログとユニットのバックアップを確認する。管理者サービスの自動復旧は未保証。

## 確認

- https://sarajevo.jp/client/mock.html
- https://admin.sarajevo.jp/
- 既存トップ、ゲーム、講座の表示と主要操作
- 管理API・非公開ファイルの拒否、両ヘルスチェック

CIはHTTPで両Expressの操作・公開境界とCaddy生成を確認する。VPS、DNS、HTTPS、systemd実機動作は別途判定する。

## 2026-11-29 実機確認記録

b4a35f1を共通デプロイで配備。両サービスのローカルヘルス成功、Caddy反映をログで確認。ムームーDNSに admin のAレコード（既存sarajevo.jpと同じVPS IPv4）を追加。DNSエラーからTLSエラーへ変化後、両サイトのHTTPS表示、一般ログイン画面遷移、管理者仮ログイン・一覧表示をスマートフォンで確認。TLSエラーの詳細原因は未検証。全操作・全回帰・復旧動作は未確認。npm auditは各Expressで中1件・高1件を報告し、調査・対応判断を継続する。
