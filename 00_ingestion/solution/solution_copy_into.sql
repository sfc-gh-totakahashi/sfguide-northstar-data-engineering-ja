USE ROLE accountadmin;

-- tasty_bytes データベースを作成
CREATE OR REPLACE DATABASE tasty_bytes;

-- raw_pos スキーマを作成
CREATE OR REPLACE SCHEMA tasty_bytes.raw_pos;

/*--
ファイル形式とステージの作成
--*/

CREATE OR REPLACE FILE FORMAT tasty_bytes.public.csv_ff
type = 'csv';

CREATE OR REPLACE STAGE tasty_bytes.public.s3load
url = 's3://sfquickstarts/tasty-bytes-builder-education/'
file_format = tasty_bytes.public.csv_ff;

-- country テーブルの作成
CREATE OR REPLACE TABLE tasty_bytes.raw_pos.country
(
   country_id NUMBER(18,0),
   country VARCHAR(16777216),
   iso_currency VARCHAR(3),
   iso_country VARCHAR(2),
   city_id NUMBER(19,0),
   city VARCHAR(16777216),
   city_population VARCHAR(16777216)
);


-- country テーブルへのロード
COPY INTO tasty_bytes.raw_pos.country
FROM @tasty_bytes.public.s3load/raw_pos/country/;
