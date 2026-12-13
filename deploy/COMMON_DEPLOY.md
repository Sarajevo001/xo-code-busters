# 複数プロジェクトの共通デプロイ（静的公開 v1）

通常運用の実行方法・承認・CI・異常時対応は [デプロイ手順](README.md) を正本とする。以下は構成と内部機構の説明であり、実運用の別手順ではない。

## 現行構成

- XO側の [projects.json](projects.json) にRPG教材（/oop-rpg-workshop/）とtimer（/timer/）を登録する。各プロジェクトのdeploy.jsonが公開専用領域を宣言する。空の登録一覧を講座の公開成功とみなさない。
- deploy_projects.py は登録定義と対象リビジョンの公開定義を検証し、既存mainチェックアウトを同期して公開計画を生成する。現行実装は取得時の各mainを対象とする。XOの窓口も取得したmainを内部で固定し、SHA入力を要求しない。配備前の検証要否・結果判定と明示承認は運用手順に従い、独立した承認専用refは導入しない（#25）。HEADが異なる場合にreset --hardし、未追跡ファイルは一括削除しないが、更新対象と衝突するファイルの保存は保証しない。HEAD一致時の作業ツリーの完全一致は保証しない。新規clone・全体の原子的な復旧は未対応。
- deploy-xo.sh は一般・管理者Expressの内部更新処理。apply_caddy.py は公開計画に基づき実適用用設定を生成し、設定変更時に構文検証・バックアップ・適用・reloadを行う。同じファイル内容の場合はunchangedを返す。公開状態まで保証する機構ではない。
- RPG教材が登録されている場合、demo.sarajevo.jp の完全一致 / は src/demo/public/index.html。登録経路は各リポジトリの公開専用ディレクトリを直接配信し、旧コピー先を使用しない設計。新配置のVPS反映・旧コピー先撤去は未確認。
- 登録対象の動的公開（node・php）は未対応。XO本体の独立Express更新とは別である。

## 計画・プレビュー・検証（実適用ではない）

```bash
python3 deploy/deploy_projects.py --checkout-root /srv/GitHub
python3 deploy/deploy_projects.py --checkout-root /srv/GitHub --caddy-preview /tmp/xo-projects.preview.caddy
python3 -m unittest discover -s deploy -p 'test_deploy_projects.py' -v
python3 -m unittest discover -s deploy/tests -p 'test_*.py' -v
```

プレビューは登録経路だけを出力する。稼働中のCaddyfileを置き換えない。handle_pathはURLプレフィックスを除去する。玄関とXO本体のホストは実適用用生成処理が担当する。内部の --update を通常配備の代替として単独実行しない。

テストは期待結果との一致で判定し、失敗・未実行・判定不能を区別する。CIでの成功はVPS実機の成功を意味しない。公開安全性の実機確認（#15）は未完了。

## 2026-11-27 工程完了判定
静的公開v1の通常運用機構は完成とし、追加の実機再確認は今回の工程では要求しない。根拠：main `30ae57aa8cd30f2150c73e7aa31da36f55d2734f` のCI成功（run 45832165655、29テスト）、RPG側 `edbe0f8a358f05f3a9f375b3c84e8978ca793bc1` の docs/materials_audit.md に記録された11月26日のCaddy構文検証・適用成功と玄関・講座トップ・看板の表示・遷移確認。非公開パスの実HTTP検査、全公開ファイル一致、旧コピー先の撤去、実復旧試験は確認済みとはしない。C-1005の適合判定は証跡不足のため未確定であり、今回の運用機構の完成判定は規約適合全体の合格を意味しない。動的公開とExpress更新は別範囲。

## 履歴

初回の静的公開機構、旧玄関パス、2026-11-29の共通窓口拡張、2026-12-11の配置改訂の記録は [改訂前のGit履歴](https://github.com/Sarajevo001/xo-code-busters/blob/f799c0100fedeb14e428ccd753b923648bc09c10/deploy/COMMON_DEPLOY.md) および [配置・配備設計](../docs/decisions/application-layout-2026-12-11.md) を参照。未承認の #23 の案は現行仕様ではない。
