author: Gilberto Hernandez, Rida Safdar
id: snowflake-northstar-data-engineering
categories: snowflake-site:taxonomy/solution-center/certification/quickstart, snowflake-site:taxonomy/product/data-engineering
language: ja
summary: I-T-D フレームワークを使って、Snowflake でエンドツーエンドのデータパイプラインを構築します。
environments: web
status: Published 
feedback link: https://github.com/Snowflake-Labs/sfguides/issues


# はじめに – Snowflake によるデータエンジニアリング

> **補足（和訳版での追記）**
>
> - **この手順書は参考・自習用です。** 2026-12-23 の Meetup の当日は、CoCo 版のノートブック（[`data-eng-coco.ipynb`](../README.md)）だけを使います。
> - **所要時間:** 約60〜90分（Streamlit 版。トライアルアカウントの作成を含む）。
> - **前提条件:** SQL の基本的な知識。Snowflake のトライアルアカウント（**Enterprise／AWS／Asia Pacific (Tokyo)** を推奨。Meetup のドライランで動作を確かめたリージョンです。原文の US West (Oregon) は未検証です）。ACCOUNTADMIN ロールを使える必要があります。
> - **和訳版のファイル:** コンパニオンリポジトリのコメントや画面表示の文字列を日本語にしたものを [このリポジトリ](../README.md) に用意しています。各手順のリンクの横に「和訳版」として併記しています。和訳版のファイルは原則として行番号を原文と揃えているため、本文中の「16行目」などの指示はそのまま使えます（例外：`updated_hamburg_sales.sql` は売上の重複を直したため、行番号が変わっています。該当の手順に書いてあります）。
> - **CoCo 版と同じアカウントで行う場合:** 同じ気象データ（リスティング `GZSOZ1LLEL`）は、1つのアカウントに1回しか取得できません。続けて行うと、2回目の取得がエラー `003026` で止まります。この手順書を先に行った後で CoCo 版を行うときは、先に `DROP DATABASE IF EXISTS Pelmorex_Weather_Source_frostbyte;` を実行してください。CoCo 版の後でこの手順書を行うときは、先に CoCo 版の後片付け（teardown）を実行してください。また、CoCo 版の準備のセルは `TASTY_BYTES` を作り直すため、この手順書で作ったもの（Streamlit アプリを含む）は削除されます。
> - **つまずきやすい点:**
>   - Marketplace のデータセットを取得するとき、**データベース名を変更しないでください**。この手順書の SQL は `Pelmorex_Weather_Source_frostbyte` という名前を前提にしています。なお、リポジトリの CoCo 版ノートブック（`data-eng-coco.ipynb`）では、同じデータを `FROSTBYTE_WEATHERSOURCE` という名前で参照しています。CoCo 版を試すときは名前の違いに注意してください。
>   - `load_tasty_bytes.sql` は XL のウェアハウスを作って約1 GB のデータをロードします。完了まで数分かかります。
>   - 穴埋め（`'#'`、`/*  */`、`"INSERT NAME OF VIEW HERE"` など）は、わざとエラーになるように置かれています。エラーが出たら本文の指示どおりに埋めてください。
>   - ラボの終了後は、`TASTY_BYTES` データベースと、取得した Marketplace のデータベースを削除すると、アカウントを片付けられます。

<!-- ------------------------ -->
## 概要 

### 概要

このクイックスタートでは、Snowflake によるデータエンジニアリングに焦点を当てます。具体的には、Snowflake でエンドツーエンドのデータパイプラインを構築します。パイプラインの構築には、**取り込み（Ingestion）・変換（Transformation）・提供（Delivery）** のフレームワーク、通称 **I-T-D** を使います。

**取り込み（Ingestion）**

次の場所からデータをロードします。

* Snowflake Marketplace
* AWS S3

**変換（Transformation）**

次のものを使ってデータを変換します。

* SQL
* ビュー
* UDF（ユーザー定義関数）

**提供（Delivery）**

次のものを使って、最終的なデータ製品を提供します。

* Streamlit in Snowflake


### 前提条件
- SQL の基本的な知識

### 学習内容 
- データエンジニアリングのための Snowflake
- データパイプラインのための 取り込み・変換・提供（I-T-D）フレームワーク
- Snowflake Marketplace によるデータ共有
- AWS S3 の BLOB ストレージからデータをロードする方法
- SQL、Python、ビュー、UDF、ストアドプロシージャを使ってデータを変換する方法
- Streamlit in Snowflake を使って最終的なデータ製品を提供する方法

### 必要なもの 
- 無料の Snowflake トライアルアカウント: [https://signup.snowflake.com/](https://signup.snowflake.com/?utm_source=snowflake-devrel&utm_medium=developer-guides&trial=student&cloud=aws&region=us-west-2&utm_campaign=introtosnowflake&utm_cta=developer-guides)
- このラボを完了するためのコードが入ったコンパニオン GitHub リポジトリ: [sfguide-snowflake-northstar-data-engineering](https://github.com/Snowflake-Labs/sfguide-snowflake-northstar-data-engineering)（和訳版: [../](../README.md)）

### 作成するもの 
- Snowflake のエンドツーエンドのデータパイプライン

<!-- ------------------------ -->
## Snowflake のトライアルアカウントを作成する

このラボを完了するには、Snowflake のアカウントが必要です。無料の Snowflake トライアルアカウントで問題ありません。作成するには、次の手順に従います。

1. [https://signup.snowflake.com/](https://signup.snowflake.com/?utm_source=snowflake-devrel&utm_medium=developer-guides&trial=student&cloud=aws&region=us-west-2&utm_campaign=introtosnowflake&utm_cta=developer-guides) にアクセスします。

2. ページのフォームの最初のページに入力して、アカウントの作成を始めます。

3. フォームの次のセクションでは、Snowflake のエディションを必ず「Enterprise (Most popular)」にします。

4. クラウドプロバイダーとして「AWS – Amazon Web Services」を選びます。

5. リージョンを選びます。**Asia Pacific (Tokyo)** を推奨します（原文は US West (Oregon)。Oregon では確かめていません）。

   > **補足（和訳版）:** この手順書の範囲では AI の機能を使いません。CoCo 版を行う場合の補足：通常のトライアル（セルフサービスのトライアル）では、AI の機能は最初は使えません。クレジットカードを登録すると使えます。登録しても、有料のアカウントには切り替わらず、トライアル期間も変わりません。

6. フォームの残りに入力し、「Get started」をクリックします。

![trial](./assets/trial.png)

（画像は原文のもの。リージョンは **Asia Pacific (Tokyo)** を選びます）

<!-- ------------------------ -->
## 構築するパイプラインを理解する

Tasty Bytes は、世界の多くの国でフードトラックを運営している会社です。あなたは Tasty Bytes チームのデータエンジニアで、最近、チームのデータアナリストから次のことを知らされました。

* ドイツのハンブルク市の売上が、2月のうち数日間 $0 に落ち込んだ

データエンジニアとしてのあなたの目標は、なぜこれが起きたのかを突き止めること、そしてアナリストがハンブルクの天気を常に最新の状態で把握できるように、エンドツーエンドのデータパイプラインを構築することです。

進め方は次のとおりです。

**取り込み（Ingestion）**

* Snowflake Marketplace からリアルタイムの気象データをロードする

* AWS S3 バケットから Tasty Bytes の売上データをロードする

**変換（Transformation）**

* SQL を使って変換を行う

* データ分析に使えるビューを作成する

* 気象に関する計算を行う UDF（ユーザー定義関数）を作成し、ビューにデータを追加する

**提供（Delivery）**

* Streamlit in Snowflake を使って、最終的なインサイトと、ドイツのハンブルクの天気のリアルタイムのグラフを提供する（アプリケーションは Python で書きます）

さっそく始めましょう。

<!-- ------------------------ -->
## Snowflake Marketplace の気象データ

まず、生の気象データを Snowflake に「ロード」しましょう。実は、ここでは「ロード」という言葉は正確ではありません。

ここでは、Snowflake Marketplace にある Snowflake 独自のデータ共有の機能を使います。そのため、ロジックを書いてデータを Snowflake アカウントにコピーする必要はありません。代わりに、信頼できるプロバイダーが Snowflake Marketplace で共有している気象データに直接アクセスできます。さっそくやってみましょう。

1. Snowflake アカウントにサインインします。

2. 左のメニューで「Marketplace（マーケットプレイス）」をクリックします（日本語 UI の表記は画面で確認してください）。

3. 「Snowflake Marketplace」をクリックします。 

4. 検索バーで「pelmorex frostbyte」を検索します。

5. 最初の結果は、「Pelmorex Weather Source」プロバイダーの「Pelmorex Weather Source: Frostbyte」のはずです。このリスティングをクリックします。

6. 右側の「Get」（取得）をクリックします。

7. 表示されるダイアログで、もう一度「Get」（取得）をクリックします。データセットの名前は**変更しないでください**。

> **補足:** 取得すると、`Pelmorex_Weather_Source_frostbyte` という名前のデータベースが作られます（大文字・小文字は区別されず、`PELMOREX_WEATHER_SOURCE_FROSTBYTE` として表示されます）。後の手順の SQL はこの名前を前提にしています。CoCo 版のノートブック（`data-eng-coco.ipynb`）では `FROSTBYTE_WEATHERSOURCE` という名前を使っているため、この手順書とは名前が異なります。

これはリアルタイムのデータセットです。データをアカウントに取り込むロジックを書く必要はありません。データはプロバイダーによって管理され、常に最新の状態に保たれます。

![data](./assets/weathersource.png)

<!-- ------------------------ -->
## AWS S3 から売上データをロードする

次に、Tasty Bytes の売上データをロードしましょう。このデータは現在、AWS S3 バケットにある多数の CSV ファイルに分かれて置かれています。Snowflake の COPY INTO コマンドを使って、データを Snowflake アカウントにロードしましょう。

1. まず、新しい SQL ワークシートを作成します。

2. コンテキストを設定します。ロールを **ACCOUNTADMIN** にし、コンピューティングリソース（仮想ウェアハウス）を **COMPUTE_WH** にします。

3. 次に、ロードするデータを格納するデータベースとスキーマを作成します。ワークシートに次のように入力します。

```sql
CREATE OR REPLACE DATABASE tasty_bytes;
CREATE OR REPLACE SCHEMA raw_pos;
```

4. この2つのステートメントを選択し、SQL ワークシートの右上にある実行ボタンをクリックして実行します。

5. 次に、**sfguide-snowflake-northstar-data-engineering** リポジトリの **00_ingestion** フォルダにある [**copy_into.sql**](https://github.com/Snowflake-Labs/sfguide-snowflake-northstar-data-engineering/blob/main/00_ingestion/copy_into.sql) ファイル（和訳版: [../00_ingestion/copy_into.sql](../00_ingestion/copy_into.sql)）を開きます。このファイルの内容をコピーします。

6. 開いておいた SQL ワークシートに戻ります。前の手順で書いた2行の SQL の下に、コピーしたコードを貼り付けます。

7. まず、データを Snowflake にロードするのに必要なファイル形式を作成します。「Create a CSV file format here:」（和訳版では「ここで CSV のファイル形式を作成します」に相当するコメント）の下に、次のように入力します。

```sql
CREATE OR REPLACE FILE FORMAT tasty_bytes.public.csv_ff
type = 'csv';
```

このコマンドを実行します。

8. 次の SQL のブロック（コメント `-- Specify the file format below:`、和訳版では `-- 下でファイル形式を指定：` があるブロック）では、CSV ファイルが入った S3 バケットを指す Snowflake のステージを作成します。このブロックには、ロードに必要なファイル形式の引数がまだありません。`url` パラメーターの下に、次のように入力します。

```sql
file_format = tasty_bytes.public.csv_ff;
```

このコマンド全体を実行します。

9. 次の SQL のブロックは、**tasty_bytes.raw_pos** スキーマに **COUNTRY** というテーブルを作成します。この SQL のブロックを実行してテーブルを作成します。左側のオブジェクトピッカーで、テーブルが作成されたことを確認します。

10. では、ここまでの内容をまとめましょう。テーブルを作成したら、強力な **COPY INTO** コマンドを使って、このテーブルにデータをロードします。ワークシートの一番下の「Use the COPY INTO command...」（和訳版では「COPY INTO コマンドで country テーブルにデータをロード：」）のコメントの下に、次のように入力します。

```sql
COPY INTO tasty_bytes.raw_pos.country
FROM @tasty_bytes.public.s3load/raw_pos/country/;
```

このコマンドを実行します。コンソールに成功のメッセージが表示されるはずです。これで完了です。

**まだ終わりではありません。** **COUNTRY** テーブルには約30行のデータをロードしましたが、実際には 1 GB 近い売上データをロードする必要があります。これを1行ずつ行うことはしません。代わりに、あらかじめ用意しておいた SQL を使います。

1. **sfguide-snowflake-northstar-data-engineering** コンパニオンリポジトリの **00_ingestion** フォルダにある [**load_tasty_bytes.sql**](https://github.com/Snowflake-Labs/sfguide-snowflake-northstar-data-engineering/blob/main/00_ingestion/load_tasty_bytes.sql) ファイル（和訳版: [../00_ingestion/load_tasty_bytes.sql](../00_ingestion/load_tasty_bytes.sql)）を開きます。内容をコピーします。 

2. Snowflake に戻り、新しい SQL ワークシートを作成します。コピーした内容をワークシートに貼り付けます。

3. 右上のドロップダウンをクリックし、「Run All」（すべて実行）をクリックして、ファイル全体を一度に実行します。

補足説明:

* これにより、1 GB 近い Tasty Bytes の売上データが AWS S3 から Snowflake アカウントにロードされます。

* このスクリプトは、データのロードに使う XL のコンピューティングリソース（仮想ウェアハウス）をプログラムで作成します。ロードが終わると、そのコンピューティングリソースは削除されます。

* このワークシートには約300行の SQL があります。ただし、先ほど **COUNTRY** テーブルのために書いた SQL と同じ形なので、その 99% はもう理解できるはずです。

ファイルを実行すると、すべてのデータがアカウントにロードされているはずです。左側のオブジェクトピッカーで、すべてのテーブル（とそのデータ）が作成されたことを確認します。

これで、このラボのパイプラインの**取り込み**（Ingestion）の部分は完了です。

<!-- ------------------------ -->
## SQL によるデータ変換

必要なデータが Snowflake アカウントにそろいました。求めているインサイト（ドイツのハンブルク市の気象に関するデータ）に近づくには、SQL を使ってデータに変換を適用する必要があります。さっそく始めましょう。

1. まず、リポジトリの **01_transformation** フォルダにある [**hamburg_sales.sql**](https://github.com/Snowflake-Labs/sfguide-snowflake-northstar-data-engineering/blob/main/01_transformation/hamburg_sales.sql) ファイル（和訳版: [../01_transformation/hamburg_sales.sql](../01_transformation/hamburg_sales.sql)）を開きます。内容をコピーします。

2. Snowflake で新しい SQL ワークシートを開き、内容を貼り付けます。

このワークシートでは、ドイツのハンブルクの2月の売上に、気象に関する異常が影響しているのではないかという疑いを、SQL を使って調べます。調べてみましょう。

3. 最初の数行を実行して、コンテキストを設定します。

4. ハンブルクの売上を調べる最初の SQL のブロックを実行します。エラーになるはずです。調べたい都市と国を指定する必要があります。16行目で国として `'Germany'` を、都市として `'Hamburg'` を追加します。SQL のブロックを再実行します。

> **補足:** 国（`o.country`）は16行目、都市（`o.primary_city`）はその次の17行目にあります。どちらも `'#'` を置き換えます。
>
> **補足（ドライランで確認）:** 実際には、`'#'` のままでもエラーにはならず、28日すべての `daily_sales` が `0.0000` になります。すべて 0 になったら、16・17行目を書き換えていないことを疑ってください。正しく書き換えると、2022-02-16〜2022-02-21 の6日間だけが 0 になります。

```sql
-- Query to explore sales in the city of Hamburg, Germany
WITH _feb_date_dim AS (
    SELECT DATEADD(DAY, SEQ4(), '2022-02-01') AS date 
    FROM TABLE(GENERATOR(ROWCOUNT => 28))
)
SELECT
    fdd.date,
    ZEROIFNULL(SUM(o.price)) AS daily_sales
FROM _feb_date_dim fdd
LEFT JOIN analytics.orders_v o
    ON fdd.date = DATE(o.order_ts)
    AND o.country = '#' -- Add country
    AND o.primary_city = '#' -- Add city
WHERE fdd.date BETWEEN '2022-02-01' AND '2022-02-28'
GROUP BY fdd.date
ORDER BY fdd.date ASC;
```

**アナリストの言うとおりだったようです。** 2月には、売上の合計が 0.00 の日が何日かありました。グラフ（Chart）の機能を使うと、これを目で見て確かめられます。正しい方向に進んでいます。

5. 次に、Tasty Bytes が営業しているすべての都市に、気象データ（Snowflake Marketplace から取得したリアルタイムのデータ共有のデータ）を追加するビューを作成しましょう。`tasty_bytes.harmonized.daily_weather_v` ビューを作成する次の SQL のブロックを実行します。このビューは、後でパイプラインで使います。

```sql
-- Create view that adds weather data for cities where Tasty Bytes operates
CREATE OR REPLACE VIEW tasty_bytes.harmonized.daily_weather_v
COMMENT = 'Weather Source Daily History filtered to Tasty Bytes supported Cities'
    AS
SELECT
    hd.*,
    TO_VARCHAR(hd.date_valid_std, 'YYYY-MM') AS yyyy_mm,
    pc.city_name AS city,
    c.country AS country_desc
FROM Pelmorex_Weather_Source_frostbyte.onpoint_id.history_day hd
JOIN Pelmorex_Weather_Source_frostbyte.onpoint_id.postal_codes pc
    ON pc.postal_code = hd.postal_code
    AND pc.country = hd.country
JOIN TASTY_BYTES.raw_pos.country c
    ON c.iso_country = hd.country
    AND c.city = hd.city_name;
```

> **補足:** ここで参照している `Pelmorex_Weather_Source_frostbyte` は、Marketplace から取得したデータベースの名前です。取得するときに名前を変えた場合は、このビューの作成がエラーになります。その場合は、SQL のデータベース名を取得時の名前に置き換えてください。

6. 次の SQL のブロックは、このビューをクエリして、ハンブルクの2月の気温を調べます。このコードのブロックを実行します。実行が終わったら「Chart」（グラフ）をクリックします。特に変わったところはないようです。

```sql
-- Query the view to explore daily temperatures in Hamburg, Germany for anomalies
SELECT
    dw.country_desc,
    dw.city_name,
    dw.date_valid_std,
    AVG(dw.avg_temperature_air_2m_f) AS avg_temperature_air_2m_f
FROM harmonized.daily_weather_v dw
WHERE 1=1
    AND dw.country_desc = 'Germany'
    AND dw.city_name = 'Hamburg'
    AND YEAR(date_valid_std) = '2022'
    AND MONTH(date_valid_std) = '2' -- February
GROUP BY dw.country_desc, dw.city_name, dw.date_valid_std
ORDER BY dw.date_valid_std DESC;
```

7. ハンブルクの風速を調べる次のクエリを実行します。もう一度「Chart」（グラフ）をクリックして、このデータを可視化します。なんと、風速がハリケーンに近いほど急に強まった日がありました。**この風速が2月の売上に影響したようです。**

```sql
-- Query the view to explore wind speeds in Hamburg, Germany for anomalies
SELECT
    dw.country_desc,
    dw.city_name,
    dw.date_valid_std,
    MAX(dw.max_wind_speed_100m_mph) AS max_wind_speed_100m_mph
FROM tasty_bytes.harmonized.daily_weather_v dw
WHERE 1=1
    AND dw.country_desc IN ('Germany')
    AND dw.city_name = 'Hamburg'
    AND YEAR(date_valid_std) = '2022'
    AND MONTH(date_valid_std) = '2' -- February
GROUP BY dw.country_desc, dw.city_name, dw.date_valid_std
ORDER BY dw.date_valid_std DESC;
```

8. 売上の落ち込みの原因と思われるものが見つかったので、風速を追跡するビューを作成しましょう。このビューは、後でパイプラインで使います。次の SQL のブロックを見つけます。最初の行の `harmonized.` の直後（`--` の前）に `windspeed_hamburg` を書き込んで、その行が `CREATE OR REPLACE VIEW tasty_bytes.harmonized.windspeed_hamburg` となるようにし、ビューに名前を付けます。最後の SQL のブロックを実行して、ビューを作成します。

```sql
-- Create a view that tracks windspeed for Hamburg, Germany
CREATE OR REPLACE VIEW tasty_bytes.harmonized. --add name of view
    AS
SELECT
    dw.country_desc,
    dw.city_name,
    dw.date_valid_std,
    MAX(dw.max_wind_speed_100m_mph) AS max_wind_speed_100m_mph
FROM harmonized.daily_weather_v dw
WHERE 1=1
    AND dw.country_desc IN ('Germany')
    AND dw.city_name = 'Hamburg'
GROUP BY dw.country_desc, dw.city_name, dw.date_valid_std
ORDER BY dw.date_valid_std DESC;
```

Snowflake のビューを使うと、クエリに名前を付けて保存し、テーブルのように使えます（補足：原文は「クエリの結果を保存する」と書いていますが、通常のビューが保存するのはクエリの定義で、結果ではありません）。これは、生データの入った複数のテーブルをクエリしてインサイトを引き出すのとは対照的です。ビューに保存するクエリは、単純なものでも複雑なものでもかまいません。これにより、必要なものだけを、はるかに速くクエリできます。 

ビューは、データのどの部分に価値があるかを整理するのにも役立ち、安全なデータアクセス制御にも役立ちます。ビューを使えば、パフォーマンスを犠牲にせずにデータパイプラインを動かせます。

これらのビューは、後でパイプラインで使います。

<!-- ------------------------ -->
## 計算のための UDF（ユーザー定義関数）を作成する

パイプラインには、まだ重要なデータが足りません。アナリストから、特定の気象の測定値をメートル法で追跡してほしいと依頼されています。追跡しているのはヨーロッパ（メートル法を使う国）の都市だからです。

具体的には、気温を摂氏で、降水量をミリメートルで含めてほしいと依頼されています。

これを実現するために、テーブルにある既存のデータを受け取って必要な変換を行う、2つの UDF（ユーザー定義関数）を作成します。後でこれらを呼び出して、新しい値を導き出します。

始めましょう。

1. リポジトリの **01_transformation** フォルダにある [**udf.sql**](https://github.com/Snowflake-Labs/sfguide-snowflake-northstar-data-engineering/blob/main/01_transformation/udf.sql) ファイル（和訳版: [../01_transformation/udf.sql](../01_transformation/udf.sql)）の内容をコピーします。

2. Snowflake で新しい SQL ワークシートを開き、内容を貼り付けます。

3. この2つの SQL のブロックは、それぞれ UDF を作成します。1つは気温を華氏から摂氏に変換し、もう1つはインチをミリメートルに変換します。 

4. このコードを実行して関数を作成する前に、これらの SQL ステートメントを完成させる必要があります。それぞれの `CREATE OR REPLACE` の後に `FUNCTION` という語を追加します。`/*  */` のプレースホルダーは必ず削除してください。

```sql
CREATE OR REPLACE /*  */ tasty_bytes.analytics.fahrenheit_to_celsius(temp_f NUMBER(35,4))
  RETURNS NUMBER(35,4)
  AS
  $$
    (temp_f - 32) * (5/9)
  $$
;

CREATE OR REPLACE /*  */ tasty_bytes.analytics.inch_to_millimeter(inch NUMBER(35,4))
  RETURNS NUMBER(35,4)
  AS
  $$
    inch * 25.4
  $$
;
```

5. SQL ステートメントを完成させたら、ワークシート全体を実行します。成功のメッセージが表示され、**tasty_bytes.analytics** スキーマに関数が作成されたことを確認できます。

これで完了です。これらの関数を使って、パイプラインで使う予定のビューを拡張します。

<!-- ------------------------ -->
## UDF を適用してデータを変換する

では、UDF を使って、ビューに新しい列を追加しましょう。新しい列には、変換した気温と降水量の値が入ります。

1. リポジトリの **01_transformation** フォルダにある [**updated_hamburg_sales.sql**](https://github.com/Snowflake-Labs/sfguide-snowflake-northstar-data-engineering/blob/main/01_transformation/updated_hamburg_sales.sql) ファイル（和訳版: [../01_transformation/updated_hamburg_sales.sql](../01_transformation/updated_hamburg_sales.sql)）の内容をコピーします。

2. Snowflake で新しい SQL ワークシートを開き、内容を貼り付けます。

3. 14行目と16行目（和訳版では43行目と45行目）で UDF を呼び出して既存の値に適用し、その関数の出力を使って、対応するデータを持つ新しい列を作成していることに注目してください。

```sql
-- Apply UDFs and confirm successful execution
...
-- Code to focus on
    ROUND(AVG(analytics.fahrenheit_to_celsius(fd.avg_temperature_air_2m_f)),2) AS avg_temperature_celsius,
    ROUND(AVG(fd.tot_precipitation_in),2) AS avg_precipitation_inches,
    ROUND(AVG(analytics.inch_to_millimeter(fd.tot_precipitation_in)),2) AS avg_precipitation_millimeters,

...
```

   > **補足（和訳版での変更）:** 原文の SQL は、気象のビューと注文のビューを日付で直接結合してから合計するため、**日ごとの売上（`daily_sales`）が実際の約100倍になります**（売上が 0 の日の判定には影響しません）。和訳版の `updated_hamburg_sales.sql` は、気象と売上をそれぞれ日ごとに集計してから結合するように直してあります。列の名前は原文と同じなので、後の手順はそのまま使えます。和訳版を使う場合、行番号は原文と異なります。

4. ビューに名前を付けます。6行目（和訳版では9行目）の `harmonized.` の直後（`--` の前）に `weather_hamburg` を書き込んで、ステートメントを完成させます。その行全体は `CREATE OR REPLACE VIEW harmonized.weather_hamburg` となります。

5. ファイル全体を上から下まで実行します。成功のメッセージが表示され、左側のオブジェクトピッカーでビューが作成されたことを確認できます。

うまくいきました。SQL を使ってデータを変換してビューを作成し、UDF を使ってビューを拡張しました（そして新しいビューも作成しました）。これらの変換は、後でパイプラインで使います。

これで、このラボのパイプラインの**変換**（Transformation）の部分は完了です。

<!-- ------------------------ -->
## Streamlit in Snowflake でインサイトを提供する

必要なインサイトがそろったので、データアナリストに提供できます。具体的には、ドイツのハンブルクの天気と売上を追跡するビューがあります。では、これらのインサイトに、データアナリストが簡単にアクセスできるようにするにはどうすればよいでしょうか。

このデータを可視化する Streamlit in Snowflake のアプリを作成します。

背景として説明すると、Streamlit は、Python でデータアプリを作成するための人気のあるオープンソースの Python ライブラリです。HTML や CSS などのフロントエンドの知識は必要ありません。また、Snowflake の中でネイティブに使えるため、Snowflake 環境のデータを使うデータアプリを、強力かつ簡単に作成できます。

さっそく、アナリスト向けのアプリを作成しましょう。

1. リポジトリの **02_delivery** フォルダにある [**streamlit.py**](https://github.com/Snowflake-Labs/sfguide-snowflake-northstar-data-engineering/blob/main/02_delivery/streamlit.py) ファイル（和訳版: [../02_delivery/streamlit.py](../02_delivery/streamlit.py)。画面表示の文字列も日本語にしています）の内容をコピーします。

2. 「プロジェクト（Projects）」に移動し、「Streamlit」をクリックします（メニューの場所が変わっている場合は、左のメニューから Streamlit の一覧を開きます）。

3. 上部で、新しい Streamlit アプリを作成します。アプリの名前は「HAMBURG_GERMANY_TRENDS」にします。

4. アプリの場所として、データベースに **TASTY_BYTES** を、スキーマに **HARMONIZED** を選びます。ランタイムを選ぶ欄がある場合は **Warehouse**（既定）、ウェアハウスは **COMPUTE_WH** を選びます。その他はそのままにします。

5. アプリを作成し、起動するまで待ちます。デフォルトのサンプルアプリが自動的に表示されます。

6. コードエディターが表示されていない場合は、上部の「Edit」（編集）をクリックします。表示されている場合は、Snowflake の Python エディターで、このサンプルアプリのコードを確認できます。

7. このサンプルコードをすべて削除します。

8. 先ほど **streamlit.py** ファイルからコピーした Python のコードを貼り付けます。

このコードは、先ほど作成したビューのデータを可視化するアプリを作成します。 

9. 上部の「Run」（実行）をクリックします。エラーになるはずです。14行目で `"INSERT NAME OF VIEW HERE"` を `tasty_bytes.harmonized.weather_hamburg` に置き換え、もう一度「Run」（実行）をクリックします。

   > **補足**: 置き換えるのは引用符の中だけです。引用符（`"`）は残し、`session.table("tasty_bytes.harmonized.weather_hamburg")` となるようにしてください。引用符まで消すと `NameError` になります。

10. アプリケーションが正しく表示されるはずです。おめでとうございます。

   > **補足（和訳版）:** `use_container_width` に関する警告が出ても、グラフは表示されます。グラフの気温は華氏（°F）、降水量はインチ、風速は mph（マイル毎時）です。

![app](./assets/app.png)

わずか 54 行のコードで、データから引き出したインサイトを提供する Streamlit in Snowflake のアプリケーションを Python で作成しました。 

> **補足:** 現在のリポジトリの `streamlit.py` は 92 行です（空行やコメントを含む）。原文の「54 行」は以前の版の行数と思われます。14行目の位置は変わっていません。

上部の「Share」（共有）をクリックして、Snowflake アカウントの関係するアナリストのロールとアプリを共有することもできます。

このアプリケーションで、エンドツーエンドのデータパイプラインが完成しました。これで、このラボのパイプラインの**提供**（Delivery）の部分は完了です。

<!-- ------------------------ -->
## まとめとリソース

### まとめ

おめでとうございます。**取り込み（Ingestion）・変換（Transformation）・提供（Delivery）** のフレームワーク、通称 **I-T-D** を使って、Snowflake でエンドツーエンドのデータパイプラインを構築しました。行ったことを振り返りましょう。 

### 学習した内容

ドイツのハンブルク市にある Tasty Bytes のフードトラックの天気と売上のデータを追跡するデータパイプラインを構築しました。I-T-D フレームワークの一環として、次のことを行いました。

**取り込み（Ingestion）**

次の場所からデータをロードしました。

* Snowflake Marketplace
* AWS S3

**変換（Transformation）**

次のものを使ってデータを変換しました。

* SQL
* ビュー
* UDF（ユーザー定義関数）

**提供（Delivery）**

次のものを使って、最終的なデータ製品を提供しました。

* Streamlit in Snowflake

おめでとうございます。 

### リソース

その他のリソースは、次を参照してください。

* パイプラインで使ったオブジェクトは、Snowpark for Python を使って構築することもできます。そのためのコードは、[リポジトリの **hamburg_sales_snowpark.ipynb** ノートブックファイル](https://github.com/Snowflake-Labs/sfguide-snowflake-northstar-data-engineering/blob/main/01_transformation/hamburg_sales_snowpark.ipynb)（和訳版: [../01_transformation/hamburg_sales_snowpark.ipynb](../01_transformation/hamburg_sales_snowpark.ipynb)）にあります。

* 開発者向けの [Snowflake Northstar](https://www.snowflake.com/en/developers/northstar/) で詳しく学べます。
