# はじめよう：Snowflake でのデータエンジニアリング（CoCo 版）

> **補足:** この手順書は、Expedition Meetup（2026-12-23）用の**補足資料**です。当日の手順は、すべて CoCo 版のノートブック [`data-eng-coco.ipynb`](../README.md) の中にあります。**迷ったときは、ノートブックの説明を優先してください。** ここでは、全体の流れ、ノートブックの外で行う画面操作（接続の設定、Snowflake CoWork、最後の停止）、ドライランで分かった注意点をまとめます。
>
> 原文のノートブックが参照している「Deliver With Cortex Agent and CoWork」の章は、2026-11-24 時点で公式には公開されていません。提供（Delivery）の部分は、ドライランで動作を確かめた内容をもとに補ったもので、**公式の手順書とは異なる場合があります**。

## 全体の流れ

すべてノートブックの中で、上から順に進めます（**Run all（すべて実行）は使わないでください**）。

| 段階 | 作るもの | 目安 |
|---|---|---|
| 準備 | 接続、`TASTY_BYTES`（`RAW_POS` / `HARMONIZED` / `ANALYTICS`）、Marketplace の気象データ `FROSTBYTE_WEATHERSOURCE`、`RAW_POS` の空のテーブル7つ、`ANALYTICS.ORDERS_V` | 15分 |
| 取り込み（Ingestion） | CoCo で、ファイル形式 `CSV_FF`、ステージ `S3LOAD`、`COUNTRY` と残り6テーブルのロード | 20分 |
| 変換と謎解き（Transformation） | CoCo で UDF `FAHRENHEIT_TO_CELSIUS`・`INCH_TO_MILLIMETER` を作り、Dynamic Table 4つはセルをそのまま実行。売上と気象を日付で突き合わせるクエリ | 20分 |
| 提供（Delivery） | Semantic View `TASTY_BYTES_HAMBURG_SV`、Cortex Agent `TASTY_BYTES_HAMBURG_AGENT`、Snowflake CoWork での質問 | 20分 |
| まとめと後片付け | 振り返り、作ったものの削除と、ノートブックのサービスの停止 | 10分 |

章の目安は、ノートブックの冒頭の「章ごとの目安」と同じです。合計は約85〜90分です（接続と CoWork のサインインを含む。トライアルアカウントの作成とノートブックのアップロードは含まない）。**目安より10分以上遅れたら、講師かアシスタントに声をかけてください**（追いつくための SQL があります）。

## 前提条件

- トライアルアカウント（**Enterprise／AWS／Asia Pacific (Tokyo)** を推奨）と `ACCOUNTADMIN` ロール。ドライランで動作を確かめたのは AWS 東京だけです。US West (Oregon) などほかのリージョンは未検証です。
- **当日は、AI の機能（CoCo、Cortex Agent など）を使えるようにした専用のトライアルを使います。**
  - 補足：通常のトライアル（セルフサービスのトライアル）では、AI の機能は最初は使えません。クレジットカードを登録すると使えます。登録しても、有料のアカウントには切り替わらず、トライアル期間も変わりません。
- ウェアハウス `COMPUTE_WH`（トライアルアカウントの既定）
- **業務で使っているアカウントでは実行しないでください。** `TASTY_BYTES` を作り、アカウントの設定 `CORTEX_ENABLED_CROSS_REGION` を変更します。
- **準備（setup）のセルは必ず全部実行してください。** `GRANT DATABASE ROLE SNOWFLAKE.CORTEX_AGENT_USER ...` と `ALTER ACCOUNT SET CORTEX_ENABLED_CROSS_REGION = 'ANY_REGION';` は、Cortex Agent と CoWork に必要です。ドライラン④・⑤で、新しいトライアルアカウントでも成功することを確かめました。

## ノートブックに接続する（アイドル時間の設定）

1. ノートブック上部の、実行ボタンの右にある **接続（Connect）** をクリックします。
2. 接続の画面（**Connect your notebook**）で **Service settings** をクリックして開き、**Idle timeout** を **30 minutes** にします（既定は 24 hours）。ほかは既定値のまま **Create and connect** を押します。接続には2〜4分かかります。
   - 画面が出ずに接続が始まった場合は、接続が終わってから ▼ を押し、サービス名の行にマウスを乗せて、鉛筆のアイコン（**Edit**）から **Idle timeout** を **30 minutes** にして **Save** します。
3. 接続が切れた場合は、もう一度 **接続（Connect）** を押します。作ったデータベースやテーブルは残っているので、止まったセルから再開します。

（補足: 画面の表記は 12/22 の最終通しで確かめます。表記が違う場合は、画面の表記に従ってください）

## ノートブックの手順（要約）

| 段階 | 内容 | ドライランの結果（✅ 確認のセルの期待値） |
|---|---|---|
| 準備 | データベースと3つのスキーマを作成し、権限と設定を変更する | 成功 |
| 気象データ | 利用規約に同意し、リスティング `GZSOZ1LLEL` から `FROSTBYTE_WEATHERSOURCE` を作成する | 成功 |
| 空のテーブル | `RAW_POS` の空のテーブル7つと `ORDERS_V` を作成する | 成功 |
| 取り込み STEP 1〜2（CoCo） | ファイル形式 `CSV_FF`、ステージ `S3LOAD` | 名前と種類が一致 |
| 取り込み STEP 3（CoCo） | `COUNTRY` をロード | 30行 |
| 取り込み STEP 4（CoCo） | `LOAD_WH`（LARGE）を作り、残り6テーブルをロードして `LOAD_WH` を削除 | FRANCHISE 335、LOCATION 13,093、MENU 100、TRUCK 450、ORDER_HEADER 248,201,269、ORDER_DETAIL 673,655,465 |
| 変換 UDF-1・2（CoCo） | UDF 2つ | `FAHRENHEIT_TO_CELSIUS(212)` = 100、`INCH_TO_MILLIMETER(1)` = 25.4 |
| 変換（Dynamic Table。セルをそのまま実行） | Dynamic Table 4つ | `dt_check` の `result` が OK（目安：`DAILY_WEATHER_DT` 約29万行、`WINDSPEED_HAMBURG_DT`・`WEATHER_HAMBURG_DT` 約2,900行、`SALES_HAMBURG_DT` 3,000行。気象データは日々少し増える） |
| 謎を解く | 売上が0の日と風速の突き合わせ | 2022年2月16日〜21日の6日間 |
| 提供（1）（2） | Semantic View と Cortex Agent を SQL のセルで作成する | 成功 |

### CoCo を使うときの注意

- **CoCo が提案した SQL は、承認（Allow）を押す前に必ず確かめてください。** テーブルやデータベースの `CREATE OR REPLACE`、`DROP`、`TRUNCATE` が含まれていたら、承認せずにスキップ（Skip）します。自動承認には変えないでください。
- CoCo は `CREATE` と `CREATE OR REPLACE`、`IF NOT EXISTS` を使い分けることがあります。ファイル形式やステージなら、名前と種類が一致していれば問題ありません。
- CoCo が「`FORMAT_NAME` と `ERROR_ON_COLUMN_COUNT_MISMATCH` は一緒に書けない」と言うことがあります。ノートブックの期待される出力のままでロードできるので、そちらを使ってください。
- プロンプトの `@` で候補の一覧が開いたら、候補はクリックせず、Esc キーなどで一覧を閉じてから送ります。
- CoCo が英語で返事をすることがあります。そのまま進めてかまいません（日本語にしたいときは「日本語で答えてください」と送ります）。
- 取り込みの STEP 4 では、承認を求められる回数が多くなります（**3〜8回ほど**：作成1、COPY INTO 1〜6、削除1。`USE` は承認なしで実行されることがあります）。6つの `COPY INTO` の承認はまとめて並ぶことがあるので、パネルを下までスクロールして承認待ちが残っていないか確かめます。
- **承認は3段で判断します。** 1. 各 STEP の「✔ Allow の前にここを確かめる」がすべてそろい、危ない言葉がなければ Allow。2. 1つでも違えば Skip して、プロンプトをもう一度送る。3. 2回だめなら、期待される SQL を新しい SQL セルに貼って実行する。**名前が同じでも、テーブルやデータベースの `CREATE OR REPLACE` は Skip** です。
- CoCo が止まったら、各 STEP の「期待される SQL」を新しい SQL セルに貼って実行します。STEP をまたいで遅れたら、手を挙げてアシスタントから追いつき用の SQL を受け取ります。

## 提供（Delivery）：Semantic View → Cortex Agent → CoWork

Semantic View と Cortex Agent は、**ノートブックの「提供（1）」「提供（2）」の SQL のセルで作ります**（SQL はノートブックにあるので、この手順書には載せていません）。画面での作り方も、ノートブックの補足に書いてあります。

> **注意:** Semantic View のメトリクスに列と同じ名前（例: `avg_temperature_celsius`）を付けると、エラー（010215）になります。ノートブックの SQL を変えずに使ってください。

### CoWork で質問する

> **最初に：** CoWork は、開いたタブの中に表示されます（その画面からノートブックが消え、CoWork の画面からは戻れません）。質問文をコピーしてから、**新しいタブで Snowsight を開き**、そこで次の操作をします。ノートブックのタブは閉じないでください。

1. Snowsight の左のメニューで **AI**（以前の名前は AI & ML）→ **Agent Studio** を開き、**Agents** を選びます。
2. 一覧から **Tasty Bytes Hamburg Analyst**（`TASTY_BYTES_HAMBURG_AGENT`）を選びます。
3. **プレビュー（Preview）** タブを開き、**Preview in Snowflake CoWork** を押します。CoWork の画面が、そのタブの中に表示されます（**Add to Snowflake CoWork** は押せなくてかまいません）。
4. 初めて開くと、**Snowflake のサインイン画面**（Sign in to Snowflake）が表示されることがあります。トライアルアカウントのユーザー名とパスワードでサインインします。
   - 案内（Agent readiness など）が出たら × で閉じます。推奨の操作と、Agent Studio の画面の **Settings** は押しません（CoWork の画面の Settings は開いてかまいません）。
5. 次の質問を送ります。

```text
2022年2月にハンブルクの売上がゼロになった日と、それぞれの日の風速を教えてください。
```

**期待される答え（言い回しは毎回変わります）:** 2022年2月16日〜21日の6日間、売上は 0 USD。最大風速は 47.7〜66.5 mph で、最も強かったのは2月19日の 66.5 mph。

- ドライラン⑤・⑧では、CoWork の画面でもこの答えが返ることを確かめました。

6. 質問が終わったら、**ノートブックのタブに戻ります。** 閉じてしまった場合は、新しいタブで Snowsight を開き、左メニューの **Workspaces** から `data-eng-coco.ipynb` を開き直します。

これで、売上がゼロになった原因が、2022年2月中旬の強風（暴風）と重なっていることを確かめられました。

## 後片付けと停止（必ず実行してください）

1. ノートブックの **後片付け（teardown）** のセルを実行します。`TASTY_BYTES` を削除すると、Semantic View と Cortex Agent もまとめて削除されます。気象データ `FROSTBYTE_WEATHERSOURCE` と、残っていた場合の `LOAD_WH` も削除されます。
2. 直後の3つの ✅ 確認のセル（`teardown_check`、`teardown_wh_check`、`teardown_agent_check`）を実行し、`result` がすべて **OK：…** なら、後片付けは完了です。
3. 最後に、ノートブックのサービスを止めます。止めないと、アイドルタイムアウトまでクレジットを消費します。
   1. 上部の **Connected** の右の ▼ をクリックし、**Connected service** の下にあるサービス名の行にマウスを乗せて、右端に出る一時停止のアイコン（⏸。名前は Suspend service）をクリックします。鉛筆は Edit、ごみ箱は Delete なので押しません。
   2. 確認の画面で **Suspend** を押し、表示が **Connect** に戻れば完了です。
   - アイコンが見つからないとき：**Manage service** → 一覧のサービス → 右上の **⋯** → **Suspend**。
   - それでも止められないとき：**Shut down kernel** でもかまいません。アイドル時間を30分にしてあれば、最後にセルを実行してから30分で自動で止まります。

> **アカウントの設定を元に戻したい場合:** `CORTEX_ENABLED_CROSS_REGION` は後片付けでは戻しません。戻したい場合は、新しい SQL セルで、準備のセルの実行前の値に戻します。実行前の値が既定値（`DISABLED`）だった場合は `ALTER ACCOUNT UNSET CORTEX_ENABLED_CROSS_REGION;`、ほかの値だった場合は `ALTER ACCOUNT SET CORTEX_ENABLED_CROSS_REGION = '<実行前の値>';` を実行します（UNSET は既定値に戻すだけで、実行前の値には戻しません）。

## 出典

- 原文：[Snowflake-Labs/sfguide-snowflake-northstar-data-engineering](https://github.com/Snowflake-Labs/sfguide-snowflake-northstar-data-engineering)（コミット `73a9f894bbb976bbdf698e0df997f660cf694fc0`、2026-11-24 取得）の `data-eng-coco.ipynb`
- 提供（Delivery）の章と、この手順書の補足は、Meetup のドライラン（2026-11-24〜27）の結果をもとに書いたものです。
