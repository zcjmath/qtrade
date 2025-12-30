"""
股票详情弹窗组件
包含K线图、新闻、指标三个Tab
"""
import streamlit as st
from .chart_tab import render_chart_tab
from .news_tab import render_news_tab
from .metrics_tab import render_metrics_tab


def render_detail_modal(stock_data: dict):
    """
    渲染股票详情弹窗

    Args:
        stock_data: 股票详细数据，包含stock_code, stock_name, kline_data, news, indicators
    """
    if not stock_data:
        st.warning("⚠️ 暂无数据")
        return

    # 标题
    st.subheader(f"📊 {stock_data.get('stock_name', '')} ({stock_data.get('stock_code', '')})")

    # Tab导航
    tab1, tab2, tab3 = st.tabs(["📈 K线图", "📰 新闻", "📊 指标"])

    with tab1:
        render_chart_tab(stock_data.get('kline_data', []))

    with tab2:
        render_news_tab(stock_data.get('news', []))

    with tab3:
        render_metrics_tab(stock_data.get('indicators', []))
