"""
回测分析页面
提供策略回测功能
"""
import streamlit as st
from components.backtest_form import render_backtest_form, render_preset_buttons
from components.backtest_results import render_backtest_results
from services.api_client import APIClient
from styles.theme import CUSTOM_CSS

# 页面配置
st.set_page_config(
    page_title="QTrade回测分析",
    page_icon="🔬",
    layout="wide"
)

# 应用自定义CSS
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# 初始化API客户端
if "api_client" not in st.session_state:
    st.session_state.api_client = APIClient()

api_client = st.session_state.api_client

# 初始化回测结果存储
if "backtest_result" not in st.session_state:
    st.session_state.backtest_result = None

# 页面标题
st.title("🔬 策略回测分析")
st.markdown("---")

# 说明
with st.expander("📖 回测功能说明", expanded=False):
    st.markdown("""
    ### 回测功能

    使用历史数据验证交易策略的有效性,评估策略的盈利能力和风险水平。

    **核心指标**:
    - **胜率**: 盈利交易占总交易的比例(目标>55%)
    - **夏普比率**: 风险调整后收益,越高越好(>1.0为良好)
    - **最大回撤**: 从峰值到谷值的最大跌幅(建议<20%)
    - **年化收益率**: 年化后的总收益率

    **回测原理**:
    1. 根据历史信号数据生成买入信号
    2. 在信号触发后的下一交易日开盘价买入
    3. 持有指定天数后收盘价卖出
    4. 统计所有交易的收益率和风险指标

    **参数说明**:
    - **信号阈值**: 只买入综合信号大于此值的股票
    - **持仓天数**: 每次买入后持仓的交易日数量
    - **初始资金**: 用于计算回撤等指标的基准资金
    """)

st.markdown("---")

# 快速预设按钮
preset_params = render_preset_buttons()
if preset_params:
    with st.spinner("🔄 正在运行预设回测..."):
        result = api_client.run_backtest(**preset_params)
        st.session_state.backtest_result = result

st.markdown("---")

# 回测表单
params = render_backtest_form()

if params:
    with st.spinner("⏳ 正在运行回测,请稍候..."):
        try:
            result = api_client.run_backtest(**params)
            st.session_state.backtest_result = result

            if "error" in result:
                st.error(f"❌ 回测失败: {result['error']}")
            else:
                st.success("✅ 回测完成!")
        except Exception as e:
            st.error(f"❌ 回测失败: {e}")

st.markdown("---")

# 显示回测结果
if st.session_state.backtest_result:
    render_backtest_results(st.session_state.backtest_result)
else:
    st.info("💡 请设置回测参数后点击\"开始回测\"按钮,或选择快速预设场景")

# 侧边栏 - 提示和帮助
with st.sidebar:
    st.title("💡 使用提示")

    st.markdown("### 📊 如何解读回测结果")
    st.markdown("""
    **优秀策略标准**:
    - 胜率 > 55%
    - 夏普比率 > 1.5
    - 最大回撤 < 15%

    **良好策略标准**:
    - 胜率 > 50%
    - 夏普比率 > 1.0
    - 最大回撤 < 25%
    """)

    st.markdown("---")

    st.markdown("### ⚠️ 注意事项")
    st.markdown("""
    1. **历史不代表未来**: 回测结果仅供参考
    2. **避免过度拟合**: 不要反复调参追求完美回测
    3. **交易成本**: 实际交易需考虑手续费和滑点
    4. **流动性风险**: 回测假设能以目标价格成交
    5. **样本偏差**: 确保回测样本足够大且具代表性
    """)

    st.markdown("---")

    st.markdown("### 🎯 优化建议")
    st.markdown("""
    **如果胜率偏低**:
    - 提高信号阈值(如0.6→0.7)
    - 调整持仓天数
    - 检查信号计算逻辑

    **如果回撤过大**:
    - 降低仓位
    - 增加止损机制
    - 分散投资标的

    **如果收益偏低**:
    - 增加交易频率
    - 优化信号权重
    - 考虑趋势跟踪
    """)

    st.markdown("---")

    if st.button("🔄 清除回测结果"):
        st.session_state.backtest_result = None
        st.rerun()

# 页脚
st.markdown("---")
st.caption("QTrade策略回测系统 | 基于历史数据的策略验证 | MVP版本")
