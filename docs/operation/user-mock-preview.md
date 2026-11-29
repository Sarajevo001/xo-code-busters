# ユーザー管理モック確認手順

2026-11-29決定方針。認証・DB・実管理APIなし。実際の認証情報は入力しない。一般・管理者の独立Expressを使用し、SSH転送は不要。

## VPS反映（承認後）

共通デプロイを一度実行する。Git同期、講座更新、一般・管理者Expressの独立した更新処理、Caddy適用の順に実行する。DNSの admin.sarajevo.jp がVPSを指すこと、sudo権限を事前確認する。

```bash
cd /srv/GitHub/Sarajevo001/xo-code-busters
bash deploy/deploy.sh
```

共通デプロイは追跡ファイルを上書きする。全工程は原子的ではない。Expressのローカル確認成功後にCaddyを適用する。個別デプロイの外部コマンドは未提供。異常時は追加操作を止め、ログとユニットのバックアップを確認する。管理者サービスの自動復旧は未保証。

## 確認

- https://sarajevo.jp/client/mock.html
- https://admin.sarajevo.jp/
- 既存トップ、ゲーム、講座の表示と主要操作
- 管理API・非公開ファイルの拒否、両ヘルスチェック

CIはHTTPで両Expressの操作・公開境界とCaddy生成を確認する。VPS、DNS、HTTPS、systemd実機動作は別途判定する。
