# XO-Code Busters デプロイ手順

## 現行の共通デプロイ（2026-11-30）

VPSの通常デプロイユーザー（通常 debian）でSSHログインし、承認後に実行する。

```bash
cd /srv/GitHub/Sarajevo001/xo-code-busters
bash deploy/deploy.sh
```

GitHub mainへのXO自身の同期、登録講座の同期、一般・管理者Expressの更新とローカル確認、Caddy設定の生成・検証・バックアップ・適用・reloadを順に行う。Git管理対象は承認済みの同期方針に従って reset --hard で更新される。未追跡ファイルの保存は衝突時には保証しない。複数リポジトリ・サービス全体の原子的復旧は保証しない。既存チェックアウトを前提とし、新規cloneは行わない。

deploy/deploy-xo.sh は共通窓口から呼び出される内部処理であり、単独実行しない。従来の一時ファイル取得による専用手順は現行方式ではない。Caddyfileを直接上書きしない。

## OS実行主体

- 一般系：既存 xo-code-busters（専用グループ、既存アカウントを再作成しない）。
- 管理系：xo-code-busters-admin（専用グループ、ログイン不可、ホームなし）。不足時のみ作成する。
- DB系：PostgreSQLパッケージ導入時に標準の postgres を使用する。今回作成・起動しない。
- デプロイ操作者は上記とは分離する。

内部処理はUID/GID、グループ、管理系ログインシェル・ホーム設定を検証する。各サービスの依存関係を導入し、実行ユーザーによる必要ファイルへのアクセスを事前確認してからsystemdユニットを検証・反映・再起動する。ローカルhealth・画面応答とMainPIDの実効UID/GIDを照合し、不一致時は停止する。ユニット変更後の失敗時は当該ユニットの復旧を試行するが、既に同期したGitチェックアウト、他サービス、アカウント作成を含む全体の復旧は保証しない。

## 検証条件

- 成功：対象SHA、専用アカウントのUID/GID分離、両サービスの実効UID/GIDと専用グループの一致、ProtectSystem=strict、ローカルと公開HTTPSのhealth・主要資材応答を確認。
- 失敗：不正な実行主体、アクセス・起動・応答の異常、設定不一致。後続適用を止めて原因を確認する。
- 判定不能：実機・権限・通信・証跡不足で観測できない。CIの模擬コマンド試験や使い捨てランナーでの実行はVPS実機成功とみなさない。

一般系・管理系のVPS実機でのOS主体分離は確認済み。DB側の実行主体、専用データ権限、接続ロールはDB導入工程で確認する。依存関係監査警告は既存の保留事項であり、今回のOS主体分離の範囲外。

詳細は [共通デプロイ](COMMON_DEPLOY.md) と [システム構成設計](../docs/specification/user-management-architecture.md) を参照。

## CI実行証跡（2026-11-30）

- 基点 `776aec75faa58b47338223574a0eb3b7f3cfac89` の [run 46420300383](https://github.com/Sarajevo001/xo-code-busters/actions/runs/46420300383)：実ユーザーを参照していた模擬コマンドテストが失敗。
- 作業ブランチ `42fc49bf77a9599246790b6345b4d63026272771` の [run 46421849319](https://github.com/Sarajevo001/xo-code-busters/actions/runs/46421849319)：単体13件・結合22件成功、実systemd試験はランナーに /usr/bin/node がなく失敗。
- 修正後 `20456a2566021ee2475bae9ee1bdbdbf8f89e31a` の [run 46421928709](https://github.com/Sarajevo001/xo-code-busters/actions/runs/46421928709)：単体13件・結合22件成功。実systemd試験で初回・再実行とも両サービスのhealth、PID実効UID/GIDの分離、専用グループ、ProtectSystem=strict、マウントのro、主要静的資材の応答を確認。これはUbuntu CIランナーでの結果でありDebian VPSでの実績ではない。
- 最終統合対象とmainのCIは該当する完全SHAのActions結果を照合する。VPSへの適用前にmainのCI成功を確認する。

## VPS初回適用時のPATH不具合（2026-11-30）

main `e40fd120ff6415437a6e1a8440d868bb4acee389` のVPS実行はGit同期成功後、一般ユーザーのPATHに groupadd が見つからず停止した（ユーザー提供端末ログ）。OSユーザー作成・サービス更新・Caddy適用には到達していない。管理用コマンドは通常ユーザーのPATH検査から除外し、必要時だけ sudo 経由で /usr/sbin の絶対パスを検査・実行する。管理用PATHを持たない共通窓口の模擬回帰試験と実systemd試験を追加・更新した。旧スクリプトが自己更新前にも停止する場合に限り、通常ユーザーで `PATH="$PATH:/usr/sbin:/sbin" bash deploy/deploy.sh` を実行して更新する。rootでデプロイしない。VPS再試験は成功（下記）。

## VPS実機完了証跡（2026-11-30）

配備対象 `4bb0f232526213366d7484137cf23e638da69f36`。作業ブランチのCI [46422863430](https://github.com/Sarajevo001/xo-code-busters/actions/runs/46422863430)・[46422863365](https://github.com/Sarajevo001/xo-code-busters/actions/runs/46422863365)、mainのCI [46423029457](https://github.com/Sarajevo001/xo-code-busters/actions/runs/46423029457)・[46423029535](https://github.com/Sarajevo001/xo-code-busters/actions/runs/46423029535) は同一SHAで成功（単体13、結合24、画面6、PATH制限下の実systemd初回・再実行）。

ユーザー提供VPSログでGit同期、両Expressのローカルhealth本文status=ok・画面応答・実効UID/GID照合、Caddy設定一致（unchanged）を確認。再起動直後のcurl接続失敗はリトライで解消。

| 項目 | 一般系 | 管理系 |
|---|---|---|
| User / Group | xo-code-busters | xo-code-busters-admin |
| UID / GID | 997 / 988 | 996 / 987 |
| 所属グループ | 専用のみ | 専用のみ |
| MainPID（確認時） | 36580 | 36794 |
| ProtectSystem | strict | strict |
| NoNewPrivileges | yes | yes |
| ActiveState | active | active |

公開HTTPSはVPSからcurlで11 URLのHTTP 200を確認（本文再照合・外部端末ブラウザ操作ではない）。

- sarajevo.jp: /api/health, /, /client/mock.html, /js/user-mock.js
- admin.sarajevo.jp: /api/health, /, /app.js, /styles.css
- demo.sarajevo.jp: /, /oop-rpg-workshop/, /timer/

一般系・管理系OS主体分離の完了条件を満たした。DB導入、専用データ・秘密情報の相互アクセス拒否、実機マウントの直接確認、OS再起動・復旧・全機能回帰は対象外または未確認。npm auditは各サービス中1件・高1件の継続課題。旧版の自己更新に一時PATH補完を使用したため、修正版の通常PATHでの実機再実行は次回通常デプロイ時に確認する（CI検証済み）。記録更新のみの再デプロイは不要。
