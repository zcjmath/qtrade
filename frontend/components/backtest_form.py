"""
回测参数设置表单组件
"""
import streamlit as st
from datetime import datetime, timedelta
from typing import Dict, List


def render_backtest_form() -> Dict:
    """
    渲染回测参数设置表单

    返回:
        包含回测参数的字典,如果未提交则返回None
    """
    st.subheader("⚙️ 回测参数设置")

    with st.form("backtest_form"):
        col1, col2 = st.columns(2)

        with col1:
            # 股票代码输入
            stock_codes_input = st.text_area(
                "股票代码 (每行一个)",
                value="000001.SZ\n600000.SH\n000002.SZ",
                height=120,
                help="输入要回测的股票代码,每行一个,格式如: 000001.SZ"
            )

            # 日期范围
            start_date = st.date_input(
                "开始日期",
                value=datetime.now() - timedelta(days=365),
                max_value=datetime.now()
            )

            end_date = st.date_input(
                "结束日期",
                value=datetime.now(),
                max_value=datetime.now()
            )

        with col2:
            # 策略参数
            signal_threshold = st.slider(
                "信号阈值",
                min_value=0.0,
                max_value=1.0,
                value=0.6,
                step=0.05,
                help="只买入综合信号大于此阈值的股票"
            )

            holding_days = st.slider(
                "持仓天数",
                min_value=1,
                max_value=60,
                value=5,
                step=1,
                help="每次买入后持仓的天数"
            )

            initial_capital = st.number_input(
                "初始资金 (元)",
                min_value=10000.0,
                max_value=10000000.0,
                value=100000.0,
                step=10000.0
            )

        # 提交按钮
        submitted = st.form_submit_button(
            "🚀 开始回测",
            type="primary",
            use_container_width=True
        )

        if submitted:
            # 解析股票代码
            stock_codes = [
                code.strip()
                for code in stock_codes_input.strip().split("\n")
                if code.strip()
            ]

            # 验证输入
            if not stock_codes:
                st.error("⚠️ 请至少输入一个股票代码")
                return None

            if start_date >= end_date:
                st.error("⚠️ 开始日期必须早于结束日期")
                return None

            # 返回参数
            return {
                "stock_codes": stock_codes,
                "start_date": start_date.strftime("%Y-%m-%d"),
                "end_date": end_date.strftime("%Y-%m-%d"),
                "signal_threshold": signal_threshold,
                "holding_days": holding_days,
                "initial_capital": initial_capital
            }

    return None


def render_preset_buttons() -> Dict:
    """
    渲染预设回测场景按钮

    返回:
        如果点击了预设按钮,返回对应的参数字典;否则返回None
    """
    st.markdown("### 📋 快速预设")
    st.caption("选择常用的回测场景快速开始")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📈 沪深300 (近1年)", use_container_width=True):
            return {
                "stock_codes": ["000001.SZ", "000002.SZ", "600000.SH"],
                "start_date": (datetime.now() - timedelta(days=365)).strftime("%Y-%m-%d"),
                "end_date": datetime.now().strftime("%Y-%m-%d"),
                "signal_threshold": 0.6,
                "holding_days": 5,
                "initial_capital": 100000.0
            }

    with col2:
        if st.button("🔥 创业板 (近6个月)", use_container_width=True):
            return {
                "stock_codes": ["300001.SZ", "300002.SZ", "300003.SZ"],
                "start_date": (datetime.now() - timedelta(days=180)).strftime("%Y-%m-%d"),
                "end_date": datetime.now().strftime("%Y-%m-%d"),
                "signal_threshold": 0.65,
                "holding_days": 3,
                "initial_capital": 100000.0
            }

    with col3:
        if st.button("💎 价值投资 (近3年)", use_container_width=True):
            return {
                "stock_codes": ["600519.SH", "000858.SZ", "601318.SH"],
                "start_date": (datetime.now() - timedelta(days=1095)).strftime("%Y-%m-%d"),
                "end_date": datetime.now().strftime("%Y-%m-%d"),
                "signal_threshold": 0.7,
                "holding_days": 20,
                "initial_capital": 100000.0
            }

    return None
