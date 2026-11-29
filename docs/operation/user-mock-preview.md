# ユーザー管理モック確認手順

認証・DB・管理APIを実装しない画面レビュー専用環境。既存の公開Express、Caddy、systemdは変更しない。確認サーバーはループバック限定、配信対象は明示したモックファイルのみ。実際の認証情報を入力しない。

## VPSへの反映

既存の共通デプロイ手順（deploy/README.md）を使用する。VPSで実行する。

```bash
cd /srv/GitHub/Sarajevo001/xo-code-busters
bash deploy/deploy.sh
```

今回のモック変更は既存Expressの依存関係・サービス定義を変更しないため、XO本体専用の deploy-xo.sh は不要。共通デプロイは登録済み講座の同期とCaddy設定の検証・反映も行う。

## 確認用HTTPサーバーの位置付け

既存の一般ユーザーExpressは公開対象外のモックを配信せず、管理者Expressは認証・認可の実装まで画面配信を拒否する設計である。両者の公開範囲や拒否動作を変更しないため、既にCIで検証済みのループバック限定モック確認サーバーを一時的に使用する。恒久サービスとして登録しない。新たなデプロイスクリプトは追加しない。

共通デプロイ成功後、開発PCから次を実行する（VPS_HOSTは実際のSSH接続先に置換）。

```bash
ssh -L 3100:127.0.0.1:3100 debian@VPS_HOST 'cd /srv/GitHub/Sarajevo001/xo-code-busters && node src/mock-preview/server.js'
```

SSH接続中に開発PCのブラウザで http://127.0.0.1:3100/client/mock.html と http://127.0.0.1:3100/admin/ を開く。終了はCtrl+C。ポート3100を外部公開しない。既存アプリへのリンクは公開サイト https://sarajevo.jp/apps/ 以下で別途確認する。モック確認サーバーではアプリを配信しない。

## 判定

HTTP経由の主要操作、入力検証、ログアウト、非対象ファイルの拒否をCIで確認する。VPS実機でのSSH接続、画面レビューは別途確認し、未実施を合格扱いしない。
