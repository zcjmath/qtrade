"""
股票列表表格组件
显示股票列表，建议列颜色标记
"""
import streamlit as st
import pandas as pd
from typing import List, Dict


def render_stock_table(stocks: List[Dict]):
    """
    渲染股票列表表格

    Args:
        stocks: 股票列表
    """
    if not stocks:
        st.warning("📭 未找到符合条件的股票，请调整筛选条件")
        return

    # 转换为DataFrame
    df = pd.DataFrame(stocks)

    # 重命名列
    column_mapping = {
        "stock_code": "股票代码",
        "stock_name": "股票名称",
        "industry": "行业",
        "short_signal": "短期信号",
        "mid_signal": "中期信号",
        "long_signal": "长期信号",
        "combined_signal": "综合信号",
        "recommendation": "交易建议",
        "signal_date": "信号日期"
    }

    # 选择并重命名列
    display_columns = [
        "股票代码", "股票名称", "行业",
        "短期信号", "中期信号", "长期信号",
        "综合信号", "交易建议"
    ]

    df_display = df.rename(columns=column_mapping)

    # 格式化数字列
    numeric_columns = ["短期信号", "中期信号", "长期信号", "综合信号"]
    for col in numeric_columns:
        if col in df_display.columns:
            df_display[col] = df_display[col].apply(
                lambda x: f"{x:.2f}" if pd.notna(x) else "-"
            )

    # 显示表格
    st.dataframe(
        df_display[display_columns],
        use_container_width=True,
        hide_index=True,
        height=600
    )

    # 显示统计信息
    st.caption(f"📈 共找到 {len(stocks)} 只股票")

    # 显示建议统计
    if "recommendation" in df.columns:
        recommendation_counts = df["recommendation"].value_counts()
        col1, col2, col3 = st.columns(3)

        with col1:
            buy_count = recommendation_counts.get("买入", 0)
            st.metric("买入", f"{buy_count}只", delta=None, delta_color="inverse")

        with col2:
            hold_count = recommendation_counts.get("持有", 0)
            st.metric("持有", f"{hold_count}只")

        with col3:
            sell_count = recommendation_counts.get("卖出", 0)
            st.metric("卖出", f"{sell_count}只", delta=None, delta_color="normal")


def get_stock_selector(stocks: List[Dict]) -> str:
    """
    获取股票选择器

    Args:
        stocks: 股票列表

    Returns:
        str: 选中的股票代码
    """
    if not stocks:
        return None

    # 创建股票选项
    stock_options = {
        f"{stock['stock_code']} - {stock['stock_name']}": stock['stock_code']
        for stock in stocks
    }

    # 选择框
    selected = st.selectbox(
        "点击选择股票查看详情:",
        options=list(stock_options.keys()),
        index=0,
        key="stock_selector"
    )

    return stock_options.get(selected)
