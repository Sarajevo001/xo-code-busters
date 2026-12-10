# DB製品の選定（2026-12-10）

## 1. 決定

XO-Code Bustersの主DBとしてPostgreSQLを正式採用する。これは2026-12-10の判断であり、以前の候補（仮決め）を遡って正式決定だったものと扱わない。[Issue #14](https://github.com/Sarajevo001/xo-code-busters/issues/14) に記録された決定状態の不一致を本決定と関連文書の整合によって解消する。

ユーザー承認原文：「PostgreSQLが最適であるという判断ができるなら、それで決定で問題ありません。」「確定した上で、GitHubにも、理由や比較条件なども含めた上で保存しておいてください。」

## 2. 選定対象・比較条件

対象は一般的なゲームポータルのユーザー管理、商品、購入・決済、権利付与等の永続化を担う主DB。既存の[システム構成設計](../specification/user-management-architecture.md)、[ロードマップ](../overview/roadmap.md)、[共通DBアクセス基盤設計方針](../specification/database-access-architecture.md) を前提とする。

判断原則：単に「使えなくはない」製品ではなく、当該用途に適している製品を選ぶ。C-1306、C-1502、C-1505に従い、必要条件を満たす製品の中から現在の要求・計画・制約に対して最善の案を選ぶ。特定製品の機能数や性能順位だけでは判断しない。

| 比較条件 | 位置付け・具体的な判断基準 | 出所 |
|---|---|---|
| サーバー構成 | 独立したDBサーバーとして一般系・管理系から接続でき、将来の物理分離に対応できる | 承認済み構成設計 |
| データ整合性 | トランザクション、制約及び並行更新の制御を利用でき、購入・決済・権利付与等の整合性を設計できる | 計画済み業務要求 |
| アクセス制御 | DB接続主体を分離し、テーブル等への最小権限を設定できる | 確認台帳A-02・共通標準 |
| アプリケーション連携 | Node.jsから利用可能で、パラメータバインド・全SQLログの統制を実現する選択肢がある。具体的な適合性は基盤設計・実証で確認する | C-306・共通DBアクセス基盤設計 |
| 導入・運用 | Debian VPSで保守可能であり、配布・更新・バックアップ・復旧の方式を設計できる | 既存環境・運用要求 |
| 経済性・継続性 | 長期運用において商用版への移行や無料版固有の容量・CPU・メモリ上限を前提としない製品を優先する | ユーザーの選定方針 |
| 普及度・知識の活用 | 開発者の利用状況、技術情報・エコシステム、既存の使用経験を評価する | ユーザーの選定方針 |

上段の構成・整合性・アクセス制御・連携・運用は選定に必要な適合条件。経済性・普及度・経験は候補間の比較条件とする。現時点で具体的な容量・負荷の数値要求は確定しておらず、性能の優劣は実測していない。

## 3. 比較結果

| 製品 | 構成・業務への適性 | 費用・運用・普及等 | 判定 |
|---|---|---|---|
| PostgreSQL | クライアント／サーバー型RDBMS、トランザクション・制約・ロール権限、Debianパッケージ、Node.jsのバインド対応ドライバーあり | 寛容なOSSライセンス。無料版固有の商用エディション制限なし。開発者調査で利用が多く、既存経験を活用できる | 採用 |
| MySQL Community Edition | 独立DBサーバー、InnoDBによるトランザクション等を利用できる。本用途に適する代替候補 | GPLの無償OSS。利用実績は豊富だが、今回の要件でPostgreSQLを上回る採用理由が確認されていない | 不採用 |
| MariaDB Server | MySQLから派生したサーバー型RDBMS、Debianパッケージあり。MySQLとは高い互換性を持つが同一製品ではない | 無償OSSの有力代替候補。今回の要件でPostgreSQLより優先する理由が確認されていない | 不採用 |
| Oracle AI Database | 独立DBサーバーとして必要な業務機能を実現可能 | 商用版の費用、26ai FreeのCPU等の制限、サポート・セキュリティパッチ非提供が長期運用方針と合わない | 不採用 |
| Microsoft SQL Server | 独立DBサーバーとして必要な業務機能を実現可能 | 商用版の費用、ExpressのCPU・メモリ・データ容量制限を負う必要がない。今回の構成で優先理由なし | 不採用 |
| SQLite | アプリケーションに組み込むDBエンジン。独立DBサーバーを標準構成としない | 無償でローカル永続化・小規模用途・一時保持等には適するが、本件の独立DBサーバー／アクセス権限構成とは異なる | 主DBの選定対象外 |

Oracle FreeとSQL Server Expressは本番使用が一律禁止された評価版ではない。不採用の理由は本件への適性・長期運用上の制約であり、他用途での実用性を否定しない。商用版の具体的な価格・見積額は今回取得していない。

普及度の参考：Stack Overflow Developer Survey 2026のDB回答者12,061人（複数回答）ではPostgreSQL 57.9%、MySQL 35.1%、MariaDB 20.3%。開発者の過去1年の利用割合であり、世界の稼働DBの市場占有率ではない。普及度だけで採否を決めない。

## 4. 採用理由と残作業

PostgreSQLは独立サーバー・トランザクション・権限管理・Node.js連携・Debian運用という要件に適し、経済性、継続性、普及度及び既存経験の比較でも合理的である。MySQL/MariaDBも適合候補であるが、現在の要求においてPostgreSQLを変更する積極的な理由がない。したがって、現時点の要件と比較条件に対する最適案としてPostgreSQLを確定する。全用途・全性能指標での絶対的な優位を主張しない。

- ORM・DBドライバー・DTO生成・トランザクション制御・ログ詳細仕様は未決定。C-306への実装適合は未検証であり、node-postgresの機能確認はドライバー採用決定ではない。
- DB製品の具体的なバージョン、パッケージ取得元、VPS資源・配置、接続制限、OS主体・DBロール、永続データ・バックアップ・復旧方式、導入と検証条件は後続のDB構成設計で確定する。
- DB構成設計、導入、基本動作・接続検証を進め、隔離された検証環境でライブラリの適合性を評価する。必要な業務・概念・横断分析は先行又は並行実施する。共通DB基盤に依存する業務機能は必要な設計・基盤の完成を待つ。
- 他DBの先行実装、共通規約の変更、既存データの移行、VPSへのインストールは今回の対象外。
- 現在の目的は製品の採否決定。候補の公式情報と既存要求の机上比較で判断材料は揃ったため、判断を左右する具体的な性能要件がない状態で追加ベンチマークは実施しない。実導入・運用適合及び性能の検証は別工程。

## 5. 参照資料（2026-12-10確認）

- [PostgreSQL 概要・機能](https://www.postgresql.org/about/)・[ライセンス](https://www.postgresql.org/about/licence/)・[Debian導入](https://www.postgresql.org/download/linux/debian/)・[DBロール](https://www.postgresql.org/docs/current/user-manag.html)
- [node-postgres Queries](https://node-postgres.com/features/queries)
- [Stack Overflow Developer Survey 2026: Databases](https://survey.stackoverflow.co/2026/technology/data/databases)
- [MySQL Community Edition](https://www.mysql.com/products/community/)・[InnoDBとACID](https://dev.mysql.com/doc/refman/26.10/en/mysql-acid.html)
- [MariaDBのDebianパッケージ](https://packages.debian.org/en/stable/database/mariadb-server)・[MySQL互換性](https://mariadb.com/docs/server/server-management/install-and-upgrade-mariadb/migrating-to-mariadb/moving-from-mysql/mysql-to-mariadb-compatibility-matrix)
- [Oracle AI Database Free FAQ](https://www.oracle.com/database/free/faq/)・[ライセンス上の制限](https://docs.oracle.com/en/database/oracle/oracle-database/26/xeinl/licensing-restrictions.html)
- [SQL Server 2025エディション別機能・制限](https://learn.microsoft.com/en-us/sql/sql-server/editions-and-components-of-sql-server-2025?view=sql-server-ver17)
- [SQLiteの適切な用途](https://sqlite.org/whentouse.html)
