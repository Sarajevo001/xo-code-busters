# XO-Code Busters デプロイ手順

## 現行の共通デプロイ（2026-12-13 コマンド改訂・VPS適用前）

VPSの通常デプロイユーザー（通常 debian）でSSHログインし、承認後に実行する。

```bash
cd /srv/GitHub/Sarajevo001/xo-code-busters
bash deploy/deploy.sh
```

操作者がSHAを指定する必要はない。取得したmainのコミットを内部で固定して自己更新し、実際のHEADとの一致を検証してからサービスを更新する。取得したSHAを出力する。CI要否・結果の判定と配備の明示承認は下記に従う。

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

一般系・管理系のVPS実機でのOS主体分離は確認済み。DB側の実行主体、専用データ権限、接続ロールはDB導入工程で確認する。OS主体分離時の依存関係監査警告は当時の範囲外。2026-12-11にGitHub上で修正・再監査・CI検証済み。VPSへの修正版適用は未実施。

詳細は [共通デプロイ](COMMON_DEPLOY.md) と [システム構成設計](../docs/specification/user-management-architecture.md) を参照。

## CI実行証跡（2026-11-30）

- 基点 `776aec75faa58b47338223574a0eb3b7f3cfac89` の [run 46420300383](https://github.com/Sarajevo001/xo-code-busters/actions/runs/46420300383)：実ユーザーを参照していた模擬コマンドテストが失敗。
- 作業ブランチ `42fc49bf77a9599246790b6345b4d63026272771` の [run 46421849319](https://github.com/Sarajevo001/xo-code-busters/actions/runs/46421849319)：単体13件・結合22件成功、実systemd試験はランナーに /usr/bin/node がなく失敗。
- 修正後 `20456a2566021ee2475bae9ee1bdbdbf8f89e31a` の [run 46421928709](https://github.com/Sarajevo001/xo-code-busters/actions/runs/46421928709)：単体13件・結合22件成功。実systemd試験で初回・再実行とも両サービスのhealth、PID実効UID/GIDの分離、専用グループ、ProtectSystem=strict、マウントのro、主要静的資材の応答を確認。これはUbuntu CIランナーでの結果でありDebian VPSでの実績ではない。
- 上記は2026-11-30の実行証跡。現行の配備判定は以下に従う。

## CI・配備許可条件（2026-12-13）

1. 配備予定のmainの完全SHAを特定する。最後に合格した関連CIの完全SHA・テスト範囲を取得し、対象までの差分を確認する。
2. 実行コード、公開資材、依存定義・ロック、配備設定・スクリプト、テスト、CI設定及びこれらの実行時依存先の変更がある場合、変更の影響範囲を含むCIを対象SHAで合格させる。未実行・実行中・失敗・不明は合格としない。対象のCIが起動しない場合は起動条件を是正するか同一SHAの必要な検証を行う。
3. 文書だけの変更で実行対象・依存・公開物・テスト・配備設定に影響しないことを差分で確認できる場合は実行テスト対象外と判定し、根拠、過去の検証済みSHAと対象SHA、変更ファイル、同一性の確認結果を記録する。必要な検証がすべて成功又は根拠付き対象外なら工程移行条件を満たす。CI不要の判定はCI実行成功ではない。必要なCIの未実施・実行中・失敗・判定不能、要否の判定不能は移行不可。配備自体も不要なら実行しない。
4. 担当者が上記の検証条件を満たしたことを判断し、配備の明示承認後に共通窓口を実行する。配備前にmainの変更が判明した場合は対象・影響を再評価する。実行ログ・実際のチェックアウトSHAと事前評価、両サービスの実効主体と稼働、公開経路を照合し、対象の相違・結果不明は完了扱いしない。登録講座も各リポジトリの対象SHA・公開定義・必要な検証を確認する。スクリプトは承認やCIを独立して判定する機構ではなく、承認から取得までのmain変更を技術的に拒否するものではない。承認専用ブランチ・JSONは設けない。
5. 配置変更初回は[設計判断記録](../docs/decisions/application-layout-2026-12-11.md)の移行計画に従う。2026-11-30に配備した旧窓口はSHA入力なしで自己更新するため、取得済みFETCH_HEADを新窓口に引き継ぐ。実際のVPSの版は再確認が必要。もし2026-12-11のSHA指定必須版が既に配備されている場合は、その旧版の手順で初回の自己更新を行う。新窓口の取得SHAとHEADが不一致ならサービス更新前に停止する。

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

## 2026-12-11 GitHub検証結果と残る適用条件

新配置・配備SHA照合・CI変更の実行検証対象は `8142a3dffdb5d3ed30044ed7c325d4a084be16aa`。mainの[デプロイCI 48752697770](https://github.com/Sarajevo001/xo-code-busters/actions/runs/48752697770)・[画面CI 48752697733](https://github.com/Sarajevo001/xo-code-busters/actions/runs/48752697733) は成功。詳細は[配置・配備設計の検証記録](../docs/decisions/application-layout-2026-12-11.md#6-github反映検証結果2026-12-11)。この記録追記は実行テスト対象外であり、VPSへの新配置配備を示さない。Issue #21のnpm依存脆弱性は下記のGitHub検証で解消。VPSにはまだ修正版を適用していない。配備承認・対象SHA照合後に適用し、実機の公開安全性（#15）を検証する。

## 2026-12-11 npm依存脆弱性の修正・再検証

Issue #21のbody-parser 2.3.0（high）を2.4.0、qs 6.16.0（moderate）を6.17.2へ更新。一般系・管理系とルートの3つのpackage-lock.jsonをnpmの通常の依存解決で更新し、対象2パッケージ以外のバージョン・package.json・アプリ実装は維持。Node.js 24の診断用ランナーでnpm ciとnpm audit --omit=devに成功（診断run 48757819678、48758453561）。ロック形式v2のルートはpackagesとdependenciesの双方を照合。診断用CIはmainへ統合しない。

修正対象SHA `83cd369c6201f19e88a283f10efd7b53a83718ba`。一般系・管理系の先行修正 d903328e77523b1858641ed5ebafc730458f2349 の作業ブランチ・main CI成功（48758012100、48758012421、48758219914、48758219776）。ルート側を含む最終修正の作業ブランチCI 48758678330、48758678339及びmainの[デプロイCI 48758878596](https://github.com/Sarajevo001/xo-code-busters/actions/runs/48758878596)・[画面/API・監査CI 48758878598](https://github.com/Sarajevo001/xo-code-busters/actions/runs/48758878598) はすべて同一対象SHAで成功。単体13、結合24、画面/API7、実systemd起動・再実行と主体分離を確認。追加したJSON APIテストで正常応答、不正JSONのHTTP 400、後続health成功を確認。3つの依存ロックのnpm監査結果は各0件。CIの中重要度以上を失敗とする監査ゲートを追加。これは監査時点で既知のnpm脆弱性に対する結果であり、あらゆる脆弱性の不存在を意味しない。VPS上の修正版導入・稼働・公開安全性は未確認。GitHub修正後の実機配備を次工程とする。
