# はじめよう：Snowflake でのデータエンジニアリング（CoCo 版・日本語）

Snowflake のハンズオン「[Snowflake Northstar: Data Engineering with Snowflake](https://github.com/Snowflake-Labs/sfguide-snowflake-northstar-data-engineering)」の CoCo 版ノートブックを、日本語で受講しやすく再構成した教材です。

架空のフードトラック企業 **Tasty Bytes** の売上データと、Snowflake Marketplace の気象データを使って、**取り込み → 変換 → 提供** のパイプラインを作ります。最後は、AI エージェントに日本語で質問して「2022年2月にハンブルクの売上が $0 になった理由」を突き止めます。

## まず開くファイル

**`data-eng-coco.ipynb`** だけで、最初から最後（後片付け）まで進められます。手順の説明、CoCo に送るプロンプト、各 STEP の確認用のセル、困ったときの対処は、すべてこのノートブックの中にあります。

| 項目 | 内容 |
|---|---|
| 対象 | Snowflake を初めて使う人（SQL の経験は少なくてかまいません） |
| 所要時間 | 約85〜90分（接続と CoWork のサインインを含む。トライアルの作成は含まない）。後片付けは約3分 |
| 必要なもの | Snowflake のトライアルアカウント（Enterprise／AWS／Asia Pacific (Tokyo) を推奨）、`ACCOUNTADMIN` ロール、ウェアハウス `COMPUTE_WH`、Google Chrome の最新版 |
| 使う機能 | Snowsight の Workspaces（ノートブック）、Snowflake CoCo、Snowflake Marketplace、`COPY INTO`、UDF、Dynamic Table、Semantic View、Cortex Agent、Snowflake CoWork |

イベントでは、AI の機能（CoCo、Cortex Agent など）を使えるようにした専用のトライアルを使います。通常のトライアル（セルフサービスのトライアル）では、AI の機能は最初は使えません。クレジットカードを登録すると使えます。登録しても、有料のアカウントには切り替わらず、トライアル期間も変わりません。

> **業務で使っているアカウントでは実行しないでください。** データベース `TASTY_BYTES` を作り、アカウントの設定 `CORTEX_ENABLED_CROSS_REGION` を変更します。「ノートブックの準備」の方法1では、API 統合 `GITHUB_NORTHSTAR_JA` も作ります。

## トライアルアカウントの作り方

1. イベントで案内された専用の申し込みページを開き、名前・メールアドレスなどを入力します。自分で試す場合は https://signup.snowflake.com/ から作れます。その場合、AI の機能を使うにはクレジットカードの登録が必要です。
2. **エディション：Enterprise／クラウド：AWS／リージョン：Asia Pacific (Tokyo)** を選びます。ドライランで動作を確かめたのは AWS 東京です。US West (Oregon) などほかのリージョンは未検証です。
3. 届いたメールのリンクからユーザー名とパスワードを設定し、Snowsight のホーム画面が表示されるところまで確かめます。

トライアルは30日間（または無料クレジットを使い切るまで）有効です。過去に同じメールアドレスでトライアルを作ったことがある場合は、別のメールアドレスを使ってください。

## ノートブックの準備

ノートブックの準備には、次の2つの方法があります。どちらで準備しても、ハンズオンの内容は同じです。

- **方法1：** この GitHub リポジトリから、ワークスペースを直接作ります。ファイルのダウンロードは要りません。
- **方法2：** ノートブックのファイルをダウンロードして、ワークスペースにアップロードします。

どちらの方法でも、画面の右上のロールは `ACCOUNTADMIN` にしておきます。

### 方法1：GitHub リポジトリから直接作る

まず、Snowflake が GitHub に接続するための **API 統合**を作ります。次に、その API 統合を使って、このリポジトリからワークスペースを作ります。

1. Snowsight の左のメニューで **ワークスペース（Workspaces）** を開きます（**プロジェクト（Projects）** の中にある場合もあります）。
2. ワークスペースのメニュー（左上のワークスペース名）で **From Git repository** を選びます。
3. **Create workspace from Git repository** の画面で、次のように入力します。

   | 項目 | 入力する値 |
   |---|---|
   | **Repository URL** | `https://github.com/sfc-gh-totakahashi/sfguide-northstar-data-engineering-ja` |
   | **Workspace name** | 好きな名前（例：`northstar-handson-ja`） |

4. 「No API integration available」と表示されたら、**＋ API Integration** を押します。**Create API Integration** の画面で次のように入力して、**Create** を押します。

   | 項目 | 入力する値 |
   |---|---|
   | **Name** | `GITHUB_NORTHSTAR_JA` |
   | **Allowed prefixes** | `https://github.com/sfc-gh-totakahashi`（欄にはじめから `https://` が入っています。`https://https://` にならないようにします） |
   | **Allowed authentication secrets** | **None** |
   | **OAuth authentication** | チェックしない |
   | **Comment** | 空欄のままでかまいません |

5. 元の画面に戻ったら、**API Integration** で `GITHUB_NORTHSTAR_JA` を選びます。認証の方法で **Public repository** を選び、**Create** を押します。
6. できたワークスペースのファイル一覧で `data-eng-coco.ipynb` をクリックして開き、ノートブックの冒頭の説明に従って進めます。

> **補足：**
> - **画面で作る代わりに SQL で作る：** 手順4の API 統合は、ワークシートで次の SQL を実行して作ることもできます。作ったあとで手順2から始めると、手順5で `GITHUB_NORTHSTAR_JA` を選べます。
>   ```sql
>   USE ROLE ACCOUNTADMIN;
>
>   CREATE OR REPLACE API INTEGRATION GITHUB_NORTHSTAR_JA
>     API_PROVIDER = git_https_api
>     API_ALLOWED_PREFIXES = ('https://github.com/sfc-gh-totakahashi')
>     ENABLED = TRUE;
>   ```
> - **API 統合が選べない：** 画面の右上のロールが `ACCOUNTADMIN` になっているか確かめます。API 統合は、今のロールで使えるものだけが表示されます。
> - **GitHub への push：** 公開リポジトリから作ったワークスペースは、GitHub に push できません。ハンズオンには影響しません。ノートブックの編集と実行はできます。
> - **後片付け：** API 統合は、ノートブックの後片付けでは削除されません。後片付けのあとに、ワークシートで `DROP API INTEGRATION IF EXISTS GITHUB_NORTHSTAR_JA;` を実行してください。

### 方法2：ファイルをダウンロードしてアップロードする

1. 配布の URL から `data-eng-coco.ipynb` をダウンロードします。このリポジトリから取る場合は、ファイルのページを開き、**Download raw file**（ダウンロードのアイコン）を押します。ファイル名が `.ipynb` で終わっていることを確かめます（`.ipynb.txt` などになっていたら、名前を直します）。
2. Snowsight の左のメニューで **ワークスペース（Workspaces）** を開きます（**プロジェクト（Projects）** の中にある場合もあります）。
3. ワークスペース（My Workspace のままでかまいません）のファイル一覧で **＋（Add new）** → **ファイルをアップロード（Upload Files）** を選び、ダウンロードしたファイルを選びます。
4. 一覧に表示された `data-eng-coco.ipynb` をクリックして開き、ノートブックの冒頭の説明に従って進めます。

画面の表記とスクリーンショットつきの手順は、当日のスライドと運営の案内を参照してください。

## ハンズオンの流れ

| 段階 | 作るもの |
|---|---|
| 準備 | データベース `TASTY_BYTES`（スキーマ `RAW_POS` / `HARMONIZED` / `ANALYTICS`） |
| 取り込み | Marketplace の気象データ `FROSTBYTE_WEATHERSOURCE`、ファイル形式 `CSV_FF`、ステージ `S3LOAD`、`RAW_POS` の7テーブル、ビュー `ORDERS_V` |
| 変換 | CoCo で UDF `FAHRENHEIT_TO_CELSIUS`・`INCH_TO_MILLIMETER` を作り、Dynamic Table 4つはセルをそのまま実行 |
| 謎を解く | 売上と気象を日付で突き合わせるクエリ |
| 提供 | Semantic View `TASTY_BYTES_HAMBURG_SV`、Cortex Agent `TASTY_BYTES_HAMBURG_AGENT`、Snowflake CoWork での質問 |
| 後片付け | 作ったものをすべて削除し、ノートブックのサービスを止める |

各段階の操作の手順は、ノートブックの各セルにあります。

## 原文からの主な変更点

この版は、原文の流れと学習内容はそのままに、次の点を変えています。ノートブックの中でも、変えた箇所に「補足（英語版の Quickstart からの変更）」と書いてあります。

| 区分 | 変更 |
|---|---|
| 進めやすさ | 冒頭に「始める前に」「ノートブックの使い方」「CoCo の使い方」を追加。最後に「困ったとき」を追加 |
| 進めやすさ | 各 STEP の直後に **✅ 確認** のセル（期待される結果つき）を追加 |
| 進めやすさ | 原文ではノートブックの外にあった「提供（Semantic View → Cortex Agent → CoWork）」を、ノートブックの中に入れた（後片付けより前に完結する） |
| 学び | 売上と気象を突き合わせる「謎を解く」クエリと、結果の読み方を追加 |
| CoCo のプロンプト | 日本語のプロンプトを、実行まで行う言い方（「〜してください」）にし、作るものの名前を先に書くようにした。英語のプロンプト（原文をもとに改善したもの）は折りたたんで併記 |
| SQL の修正 | `COUNTRY` テーブルを、ソースの CSV に合わせて7列にした（原文は5列で、列がずれてロードされていた） |
| SQL の修正 | `ORDERS_V` の `price` を明細の金額（`od.price`）にした（原文は注文の金額を明細の数だけ重複して数えていた） |
| SQL の修正 | 気象データを国（DE）で絞り、米国の同名の町 Hamburg を除いた（`DAILY_WEATHER_DT`）|
| SQL の修正 | `SALES_HAMBURG_DT` の注文数を `COUNT(DISTINCT order_id)` にし、日付スパインを番号の抜けが出ない作り方にした |
| SQL の修正 | 後片付けから、個人名を含む Git の API 統合を削除する行を外した。`LOAD_WH` の削除を追加 |
| 表記 | 用語を統一（Dynamic Table、フルリフレッシュ／増分リフレッシュ など） |
| SQL の修正（Streamlit 版用） | `01_transformation/updated_hamburg_sales.sql`：原文は気象と注文を日付で直接結合してから合計していたため、日ごとの売上が実際の約100倍になっていた。気象と売上をそれぞれ日ごとに集計してから結合するように直した（ファイルの中にコメントあり。列の名前は原文と同じで、行番号は変わった） |
| SQL の表記（Streamlit 版用） | `01_transformation/hamburg_sales.sql` 70行目と `updated_hamburg_sales.sql` のビュー名の穴埋めを、`harmonized. -- ビューの名前を入れる（-- の前に書く）` にした（ビュー名をコメントの中に書いてしまうのを防ぐ） |
| コメントの表記（Streamlit 版用） | `00_ingestion/copy_into.sql` のコメントを体言止めにそろえた。`hamburg_sales.sql` の「ビューにクエリして」を「ビューを使って」にした。`02_delivery/streamlit.py` の題を「気象と売上の推移」にした（画面に表示する文字列も和訳している。プレースホルダー `"INSERT NAME OF VIEW HERE"` は手順書と合わせるため英語のまま） |

## そのほかのファイル（参考）

`00_ingestion/`、`01_transformation/`、`02_delivery/` は、**Streamlit 版の手順書（参考・自習用。[`guide/northstar-data-engineering_ja.md`](guide/northstar-data-engineering_ja.md)）用のファイル**です。CoCo 版のノートブックでは使いません。Meetup の当日は使わず、参考・自習用です。

| フォルダー | 中身 | 注意 |
|---|---|---|
| `00_ingestion/` | 公開版で使う、ロード用の SQL（穴埋め式）と解答 | 気象データのデータベース名が `Pelmorex_Weather_Source_frostbyte` です。同じ気象データは1つのアカウントに1回しか取得できません（2回目はエラー `003026`）。Streamlit 版の後に CoCo 版を行う場合は、先に `DROP DATABASE IF EXISTS Pelmorex_Weather_Source_frostbyte;` を実行してください。CoCo 版の後に Streamlit 版を行う場合は、先に CoCo 版の後片付けを実行してください |
| `01_transformation/` | 公開版で使う、ビュー・UDF の SQL と、Snowpark 版のノートブック | `hamburg_sales_snowpark.ipynb` は、公開版で作るビュー `daily_weather_v` を前提にしています。CoCo 版のノートブックだけを進めた環境では動きません |
| `02_delivery/` | 公開版で使う、Streamlit in Snowflake のアプリ | — |

## 出典とライセンス

- 原文：[Snowflake-Labs/sfguide-snowflake-northstar-data-engineering](https://github.com/Snowflake-Labs/sfguide-snowflake-northstar-data-engineering)（コミット `73a9f894bbb976bbdf698e0df997f660cf694fc0`、2026-11-24 取得）
- 手順書の原文：[Snowflake-Labs/sfquickstarts](https://github.com/Snowflake-Labs/sfquickstarts)（master）の `site/sfguides/src/snowflake-northstar-data-engineering/`（2026-11-24 取得）
- ライセンス：sfquickstarts は [Apache License 2.0](https://github.com/Snowflake-Labs/sfquickstarts/blob/master/LICENSE) です。原文のリポジトリ（sfguide-snowflake-northstar-data-engineering）には、2026-11-27 時点で LICENSE ファイルがありません（GitHub の API でも license は未設定）。再配布の条件は、原文のリポジトリを確認してください。
- この版のファイルは、上記の原文を和訳・変更したものです。変更した箇所は「原文からの主な変更点」と、各ファイルの「原文からの変更」のコメントに書いてあります。
- 作成日：2026年11月27日（Expedition Meetup 2026-12-23 用）
