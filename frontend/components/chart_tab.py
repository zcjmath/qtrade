"""
K线图Tab组件
使用Plotly绘制K线图和成交量柱状图
"""
import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import List


def render_chart_tab(kline_data: List[dict]):
    """
    渲染K线图Tab

    Args:
        kline_data: K线数据列表，每项包含trade_date, open_price, close_price, high_price, low_price, volume
    """
    if not kline_data:
        st.info("💡 暂无K线数据")
        return

    # 数据反转（从旧到新）
    kline_data = sorted(kline_data, key=lambda x: x['trade_date'])

    # 提取数据
    dates = [item['trade_date'] for item in kline_data]
    opens = [item['open_price'] for item in kline_data]
    highs = [item['high_price'] for item in kline_data]
    lows = [item['low_price'] for item in kline_data]
    closes = [item['close_price'] for item in kline_data]
    volumes = [item['volume'] for item in kline_data]

    # 创建子图（K线图 + 成交量柱状图）
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        subplot_titles=('K线图', '成交量'),
        row_heights=[0.7, 0.3]
    )

    # K线图
    fig.add_trace(
        go.Candlestick(
            x=dates,
            open=opens,
            high=highs,
            low=lows,
            close=closes,
            name='K线',
            increasing_line_color='#FF6B6B',  # 上涨红色
            decreasing_line_color='#51CF66'   # 下跌绿色
        ),
        row=1, col=1
    )

    # 成交量柱状图
    colors = ['#FF6B6B' if closes[i] >= opens[i] else '#51CF66' for i in range(len(closes))]
    fig.add_trace(
        go.Bar(
            x=dates,
            y=volumes,
            name='成交量',
            marker_color=colors,
            showlegend=False
        ),
        row=2, col=1
    )

    # 更新布局
    fig.update_layout(
        title='',
        xaxis_title='',
        yaxis_title='价格',
        yaxis2_title='成交量',
        height=600,
        hovermode='x unified',
        xaxis_rangeslider_visible=False,
        template='plotly_dark'
    )

    # 显示图表
    st.plotly_chart(fig, use_container_width=True)

    # 显示统计信息
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "最新价",
            f"¥{closes[-1]:.2f}",
            f"{((closes[-1] - closes[-2]) / closes[-2] * 100):.2f}%" if len(closes) > 1 else None
        )

    with col2:
        st.metric("最高价", f"¥{max(highs):.2f}")

    with col3:
        st.metric("最低价", f"¥{min(lows):.2f}")

    with col4:
        avg_volume = sum(volumes) / len(volumes)
        st.metric("平均成交量", f"{avg_volume/10000:.2f}万手")
