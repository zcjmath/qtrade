"""
筛选控制栏组件
现代化设计，包含信号值范围、行业筛选、排序和快速筛选
"""
import streamlit as st
from typing import Tuple, Optional


def render_filter_bar() -> Tuple[Tuple[float, float], Optional[str], str, str]:
    """
    渲染筛选控制栏 - 现代化设计

    Returns:
        Tuple: (signal_range, industry, sort_by, order)
    """
    # 使用expander创建可折叠的筛选面板
    with st.expander("🔍 高级筛选", expanded=True):
        # 快速筛选按钮区
        st.markdown("##### 快速筛选")
        quick_filter_cols = st.columns(4)

        with quick_filter_cols[0]:
            if st.button("🔴 强烈买入", use_container_width=True, help="信号值 > 0.7"):
                st.session_state.quick_filter = "strong_buy"

        with quick_filter_cols[1]:
            if st.button("🟠 买入", use_container_width=True, help="信号值 0.6-0.7"):
                st.session_state.quick_filter = "buy"

        with quick_filter_cols[2]:
            if st.button("🟡 观望", use_container_width=True, help="信号值 0.4-0.6"):
                st.session_state.quick_filter = "hold"

        with quick_filter_cols[3]:
            if st.button("🔄 重置", use_container_width=True, help="显示全部"):
                st.session_state.quick_filter = "all"

        st.divider()

        # 详细筛选区
        st.markdown("##### 详细筛选")

        # 第一行：信号值范围
        col1, col2 = st.columns([3, 1])

        with col1:
            # 根据快速筛选设置默认值
            if 'quick_filter' not in st.session_state:
                st.session_state.quick_filter = "all"

            if st.session_state.quick_filter == "strong_buy":
                default_range = (0.7, 1.0)
            elif st.session_state.quick_filter == "buy":
                default_range = (0.6, 0.7)
            elif st.session_state.quick_filter == "hold":
                default_range = (0.4, 0.6)
            else:
                default_range = (0.0, 1.0)

            signal_range = st.slider(
                "📊 综合信号值范围",
                min_value=0.0,
                max_value=1.0,
                value=default_range,
                step=0.05,
                help="拖动滑块调整信号值范围",
                format="%.2f"
            )

            # 显示范围说明
            st.caption(f"当前范围: {signal_range[0]:.2f} - {signal_range[1]:.2f} | 覆盖度: {(signal_range[1]-signal_range[0])*100:.0f}%")

        with col2:
            # 显示筛选统计
            st.metric(
                label="范围宽度",
                value=f"{(signal_range[1]-signal_range[0]):.2f}",
                delta=None
            )

        st.divider()

        # 第二行：行业和排序
        col3, col4, col5 = st.columns([2, 2, 2])

        with col3:
            industries = [
                "🌐 全部行业",
                "💻 半导体",
                "🔋 新能源",
                "💊 医药",
                "🍷 白酒",
                "📱 消费电子",
                "🚗 汽车",
                "🏦 银行",
                "🏭 制造业",
                "🏘️ 房地产",
                "📡 通信",
                "⚡ 电力"
            ]
            industry_choice = st.selectbox(
                "🏭 行业筛选",
                industries,
                help="选择特定行业或查看全部",
                label_visibility="visible"
            )
            # 移除emoji前缀
            industry = industry_choice.split(" ", 1)[1] if " " in industry_choice else industry_choice
            industry = None if "全部" in industry else industry

        with col4:
            sort_options = {
                "🔥 综合信号 (高→低)": ("combined_signal", "desc"),
                "❄️ 综合信号 (低→高)": ("combined_signal", "asc"),
                "⚡ 短期信号 (高→低)": ("short_signal", "desc"),
                "📈 中期信号 (高→低)": ("mid_signal", "desc"),
                "🎯 长期信号 (高→低)": ("long_signal", "desc"),
                "🔤 股票代码": ("stock_code", "asc"),
            }
            sort_choice = st.selectbox(
                "📊 排序方式",
                list(sort_options.keys()),
                help="选择排序字段和方向"
            )
            sort_by, order = sort_options[sort_choice]

        with col5:
            # 显示数量限制
            limit = st.number_input(
                "📋 显示数量",
                min_value=10,
                max_value=200,
                value=50,
                step=10,
                help="限制显示的股票数量"
            )
            st.session_state.display_limit = limit

        # 筛选提示
        st.info(
            "💡 **筛选提示**: "
            "使用快速筛选按钮快速定位目标股票，"
            "或通过详细筛选进行精确控制。"
        )

    return signal_range, industry, sort_by, order


def render_filter_summary(total_stocks: int, filtered_stocks: int, signal_range: Tuple[float, float], industry: Optional[str]):
    """
    渲染筛选结果摘要

    Args:
        total_stocks: 总股票数
        filtered_stocks: 筛选后股票数
        signal_range: 信号值范围
        industry: 行业筛选
    """
    summary_cols = st.columns(4)

    with summary_cols[0]:
        st.metric(
            label="📊 总数",
            value=f"{total_stocks}",
            delta=None
        )

    with summary_cols[1]:
        st.metric(
            label="✅ 筛选结果",
            value=f"{filtered_stocks}",
            delta=f"{filtered_stocks - total_stocks}" if filtered_stocks != total_stocks else None,
            delta_color="off"
        )

    with summary_cols[2]:
        filter_rate = (filtered_stocks / total_stocks * 100) if total_stocks > 0 else 0
        st.metric(
            label="📈 筛选率",
            value=f"{filter_rate:.1f}%",
            delta=None
        )

    with summary_cols[3]:
        # 显示当前筛选条件
        conditions = []
        if signal_range != (0.0, 1.0):
            conditions.append(f"信号{signal_range[0]:.2f}-{signal_range[1]:.2f}")
        if industry:
            conditions.append(f"{industry}")

        condition_text = " | ".join(conditions) if conditions else "无筛选"
        st.metric(
            label="🎯 筛选条件",
            value=condition_text if len(condition_text) < 15 else condition_text[:12] + "...",
            delta=None
        )

    # 添加筛选建议
    if filtered_stocks == 0:
        st.warning("⚠️ 未找到符合条件的股票，建议放宽筛选范围")
    elif filtered_stocks > 100:
        st.info(f"ℹ️ 筛选结果较多（{filtered_stocks}只），建议缩小范围以便更好地分析")
