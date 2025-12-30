"""
QTrade AI驱动A股量化交易系统 - Streamlit主页面
"""
import streamlit as st
from components.risk_alert import render_risk_alert
from components.filter_bar import render_filter_bar, render_filter_summary
from components.stock_table import render_stock_table, get_stock_selector
from components.detail_modal import render_detail_modal
from services.api_client import APIClient
from styles.theme import CUSTOM_CSS

# 页面配置
st.set_page_config(
    page_title="QTrade量化看板",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 应用自定义CSS
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# 初始化API客户端
if "api_client" not in st.session_state:
    st.session_state.api_client = APIClient()

api_client = st.session_state.api_client

# 页面标题
st.title("📊 QTrade AI量化交易看板")
st.markdown("---")

# 获取VIX值并显示风险警示
try:
    vix_info = api_client.get_vix()
    render_risk_alert(vix_info)
except Exception as e:
    st.error(f"⚠️ 获取VIX数据失败: {e}")
    vix_info = {
        "vix_value": 25.0,
        "status": "normal",
        "message": "✓ 市场波动率正常 (VIX: 25.0)"
    }

# 筛选控制栏
signal_range, industry, sort_by, order = render_filter_bar()

# 获取并显示股票列表
try:
    with st.spinner("📡 正在加载股票数据..."):
        # 获取显示数量限制
        limit = st.session_state.get('display_limit', 50)

        stock_data = api_client.get_stocks(
            signal_min=signal_range[0],
            signal_max=signal_range[1],
            industry=industry,
            sort_by=sort_by,
            order=order,
            limit=limit
        )

    stocks = stock_data.get("stocks", [])
    total = stock_data.get("total", 0)

    st.markdown("---")

    # 显示筛选结果摘要
    render_filter_summary(
        total_stocks=100,  # 假设总数为100
        filtered_stocks=total,
        signal_range=signal_range,
        industry=industry
    )

    st.markdown("---")

    # 显示标题
    st.subheader(f"📈 股票列表")

    # 渲染表格
    render_stock_table(stocks)

    # 股票详情选择器
    if stocks:
        st.markdown("---")
        st.subheader("📋 股票详细分析")

        selected_stock_code = get_stock_selector(stocks)

        if selected_stock_code:
            # 获取详情按钮
            if st.button("🔍 查看详细分析", type="primary"):
                with st.spinner(f"正在加载 {selected_stock_code} 的详细分析..."):
                    try:
                        detail_data = api_client.get_stock_detail(selected_stock_code)
                        if detail_data and 'stock_code' in detail_data:
                            # 使用expander显示详情
                            with st.expander("详细分析", expanded=True):
                                render_detail_modal(detail_data)
                        else:
                            st.warning(f"⚠️ 无法获取 {selected_stock_code} 的详细数据")
                    except Exception as e:
                        st.error(f"❌ 加载详情失败: {e}")

except Exception as e:
    st.error(f"⚠️ 加载数据失败: {e}")
    st.info("💡 请确保后端API服务正在运行（http://localhost:8000）")

# 侧边栏 - 系统信息
with st.sidebar:
    st.title("ℹ️ 系统信息")

    st.markdown("### 🎯 功能状态")
    st.success("✅ Phase 1: 项目初始化")
    st.success("✅ Phase 2: 基础设施")
    st.success("✅ Phase 3: 看板展示 (MVP)")
    st.success("✅ Phase 4: 短期信号计算")
    st.success("✅ Phase 5: 股票详细分析")
    st.success("✅ Phase 6: 中期信号分析")
    st.success("✅ Phase 7: 长期信号分析")
    st.success("✅ Phase 8: 回测与数据初始化")
    st.info("⏳ Phase 9: 优化与完善")

    st.markdown("---")

    st.markdown("### 📊 当前数据状态")
    st.info("🔄 使用模拟数据演示")
    st.caption("实际部署时需配置Tushare Token")

    st.markdown("---")

    st.markdown("### 🔧 快速操作")
    if st.button("🔄 刷新数据"):
        st.rerun()

    if st.button("📖 查看API文档"):
        st.markdown("[API文档](http://localhost:8000/docs)")

    st.markdown("---")

    st.markdown("### 📚 帮助")
    st.markdown("""
    **使用说明**:
    1. 调整信号值范围筛选股票
    2. 选择行业进行细分筛选
    3. 查看VIX风险警示
    4. 根据综合信号做出投资决策

    **信号说明**:
    - 短期信号: 0-3个月技术面
    - 中期信号: 3-12个月基本面
    - 长期信号: 1年以上价值面
    - 综合信号: 加权平均 (40%+30%+30%)

    **交易建议**:
    - 🔴 买入: 综合信号 > 0.6
    - 🟠 持有: 0.3 ≤ 综合信号 ≤ 0.6
    - 🟢 卖出: 综合信号 < 0.3
    """)

# 页脚
st.markdown("---")
st.caption("QTrade AI驱动A股量化交易系统 | Powered by FastAPI + Streamlit | MVP版本")
