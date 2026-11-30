# Python パッケージをインポート
import streamlit as st
import altair as alt
from snowflake.snowpark.context import get_active_session
import pandas as pd
from snowflake.snowpark.functions import col

# 現在の認証情報（セッション）を取得
session = get_active_session()

st.title('ドイツ・ハンブルクの気象と売上の推移')

# ビューを読み込み、pandas の DataFrame を作成 
hamburg_weather = session.table("INSERT NAME OF VIEW HERE").select(
    col("DATE"),
    col("DAILY_SALES"),
    col("AVG_TEMPERATURE_FAHRENHEIT"),
    col("AVG_PRECIPITATION_INCHES"),
    col("MAX_WIND_SPEED_100M_MPH")
).to_pandas()

# 売上を100万ドル単位にした列を追加
hamburg_weather['DAILY_SALES_MILLIONS'] = hamburg_weather['DAILY_SALES'] / 1000000

# 売上グラフ用のデータを準備（第1 Y 軸）
sales_df = pd.DataFrame({
    'DATE': hamburg_weather['DATE'],
    'Measure': '日次売上（100万ドル）',
    'Value': hamburg_weather['DAILY_SALES_MILLIONS']
})

# 気象指標用のデータを準備（第2 Y 軸）。melt で縦長の形に変形
weather_df = pd.melt(
    hamburg_weather,
    id_vars=['DATE'],
    value_vars=['AVG_TEMPERATURE_FAHRENHEIT', 'AVG_PRECIPITATION_INCHES', 'MAX_WIND_SPEED_100M_MPH'],
    var_name='Measure',
    value_name='Value'
)

# 列名を凡例に表示する名前に置き換え
weather_df['Measure'] = weather_df['Measure'].replace({
    'AVG_TEMPERATURE_FAHRENHEIT': '平均気温（°F）',
    'AVG_PRECIPITATION_INCHES': '平均降水量（インチ）',
    'MAX_WIND_SPEED_100M_MPH': '最大風速（mph）'
})

# DataFrame を結合
combined_df = pd.concat([sales_df, weather_df], ignore_index=True)

# ベースとなるグラフを作成
base = alt.Chart(combined_df).encode(
    x=alt.X('DATE:T', title='日付')
).properties(
    width=700,
    height=400,
    title='ハンブルクの日次売上・気温・降水量・風速'
)

# 売上グラフを作成（独自の Y 軸）
sales_chart = base.transform_filter(
    alt.datum.Measure == '日次売上（100万ドル）'
).mark_line(color='#29B5E8', point=True).encode(
    y=alt.Y('Value:Q', title='日次売上（100万ドル）', axis=alt.Axis(titleColor='#29B5E8')),
    tooltip=['DATE:T', 'Measure:N', 'Value:Q']
)

# 気象指標のグラフを作成（独自の Y 軸）
weather_chart = base.transform_filter(
    alt.datum.Measure != '日次売上（100万ドル）'
).mark_line(point=True).encode(
    y=alt.Y('Value:Q', title='気象指標', axis=alt.Axis(titleColor='#FF6F61')),
    color=alt.Color('Measure:N', 
                   scale=alt.Scale(range=['#FF6F61', '#0072CE', '#FFC300']),
                   legend=alt.Legend(title='気象指標')),
    tooltip=['DATE:T', 'Measure:N', 'Value:Q']
)

# グラフを重ね合わせる
chart = alt.layer(sales_chart, weather_chart).resolve_scale(
    y='independent'
).configure_title(
    fontSize=20,
    font='Arial'
).configure_axis(
    grid=True
).configure_view(
    strokeWidth=0
).interactive()

# Streamlit アプリにグラフを表示
st.altair_chart(chart, use_container_width=True)
