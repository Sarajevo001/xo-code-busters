# XO-Code Busters デプロイ・運用ガイド

最終更新：2026-12-13（現行構成と過去の手順を分離。実装・VPSは変更していない）

## 1. 正本となる手順

通常デプロイ、承認・CIの判定、初回移行、異常時の対応、実機検証は [deploy/README.md](../../deploy/README.md) を正本とする。本書に別のデプロイコマンドを定義しない。GitHubへの反映とVPSへの配備は別操作とし、配備には明示承認を要する。

直接Git Pull、個別のnpm導入・systemd更新・Caddyfileのコピーを通常デプロイの代替としない。新配置と依存脆弱性修正版のVPS適用は未実施。現行実装の制約と改修候補は [Issue #23](https://github.com/Sarajevo001/xo-code-busters/issues/23) を参照（未承認の案は現行手順ではない）。

## 2. システム構成

| 公開先 | 配信主体・資材 | 実行主体 |
|---|---|---|
| sarajevo.jp | Caddy → 127.0.0.1:3000、一般系Express（src/user/server）・src/user/public | xo-code-busters |
| admin.sarajevo.jp | Caddy → 127.0.0.1:3001、管理系Express（src/admin/server）・src/admin/public 内の明示許可したモック資材 | xo-code-busters-admin |
| demo.sarajevo.jp | Caddy、src/demo/public の玄関（完全一致 /）と登録プロジェクトの公開専用領域 | Caddy |

上表のソース配置はGitHub上の現行設計・実装。新配置でのVPS稼働を確認済みとは扱わない。DBはPostgreSQL採用済み・未導入。OS実行主体はパッケージ標準のpostgresを使用する設計。

VPS配置先は `/srv/GitHub/Sarajevo001/xo-code-busters`。運用者（通常debian）と各サービスの実行主体を分離する。KAGOYA VPS、Debian 13.6、Node.js v24系は既存の構築・選定記録による。現在の稼働バージョンを再測定した結果ではない。

- [システム構成設計](../specification/user-management-architecture.md)
- [アプリケーション配置・公開境界](../decisions/application-layout-2026-12-11.md)
- [複数プロジェクトの公開方式](../../deploy/COMMON_DEPLOY.md)

## 3. 設定の管理

Caddyの実適用設定は [apply_caddy.py](../../deploy/apply_caddy.py) が、[projects.json](../../deploy/projects.json) と登録側のdeploy.jsonに基づいて生成する。deploy/caddy/Caddyfileや旧提案ファイルは全公開設定の正本ではなく、直接適用しない。

systemdは [一般系ユニット](../../deploy/systemd/xo-code-busters.service) と [管理系ユニット](../../deploy/systemd/xo-code-busters-admin.service) を共通窓口から反映する。依存関係は各サーバーのpackage-lock.jsonとnpm ciで管理する。

## 4. 状態確認・障害調査

以下は障害調査用の読取り操作であり、通常デプロイ前に毎回実行する追加手順ではない。

```bash
systemctl status xo-code-busters xo-code-busters-admin caddy --no-pager
sudo journalctl -u xo-code-busters -u xo-code-busters-admin -u caddy -n 100 --no-pager
sudo ss -ltnp
curl -i http://127.0.0.1:3000/api/health
curl -i http://127.0.0.1:3001/api/health
curl -i https://sarajevo.jp/api/health
curl -i https://admin.sarajevo.jp/api/health
```

| 現象 | 優先確認箇所 |
|---|---|
| ローカルAPIも失敗 | 該当サービス、Node.jsログ、待受、ファイル権限 |
| ローカルAPI成功・HTTPS失敗 | Caddy、公開経路、DNS・TLS |
| トップ成功・一部機能失敗 | ブラウザ開発者ツール、該当API、静的ファイル |
| 共通デプロイ異常終了 | 終了した工程とログ。正本手順の停止・復旧条件に従う |

障害時も未承認の資材・設定の変更は行わない。既存機構で全体の復旧が保証されないことを踏まえ、復旧結果を未確認のまま成功扱いしない。

## 5. 実績・旧手順

初期構築、2026-10-17・11-14の検証結果、旧Git Pull・旧Caddy設定・旧コピー先を含む記録は [改訂前のGit履歴](https://github.com/Sarajevo001/xo-code-busters/blob/f799c0100fedeb14e428ccd753b923648bc09c10/docs/operation/deployment-guide.md) に保持する。過去の手順を現行運用として実行しない。

その後の実機確認・CIは [デプロイ手順の証跡](../../deploy/README.md) と [ロードマップ](../overview/roadmap.md) を参照する。公開安全性の実機検証（#15）、旧コピー先撤去（#7）、新配置・修正版の実配備は未完了。
