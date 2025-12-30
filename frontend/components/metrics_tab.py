"""
指标Tab组件
显示技术指标和基本面指标卡片
"""
import streamlit as st
from typing import List


def render_metrics_tab(indicators: List[dict]):
    """
    渲染指标Tab

    Args:
        indicators: 指标列表，每项包含name, value, description, trend
    """
    if not indicators:
        st.info("💡 暂无指标数据")
        return

    st.markdown("### 📊 关键指标")

    # 按2列布局显示指标卡片
    cols_per_row = 2
    rows = (len(indicators) + cols_per_row - 1) // cols_per_row

    for row in range(rows):
        cols = st.columns(cols_per_row)

        for col_idx in range(cols_per_row):
            idx = row * cols_per_row + col_idx
            if idx < len(indicators):
                indicator = indicators[idx]

                with cols[col_idx]:
                    # 趋势图标
                    trend = indicator.get('trend', 'stable')
                    trend_icons = {
                        'up': '📈',
                        'down': '📉',
                        'stable': '➡️'
                    }
                    icon = trend_icons.get(trend, '➡️')

                    # 卡片容器
                    st.markdown(
                        f"""
                        <div style="
                            background-color: #1e1e1e;
                            border-radius: 10px;
                            padding: 20px;
                            margin-bottom: 10px;
                            border-left: 4px solid #00D9FF;
                        ">
                            <h4 style="margin: 0; color: #00D9FF;">{icon} {indicator.get('name', '')}</h4>
                            <h2 style="margin: 10px 0; color: white;">{indicator.get('value', '')}</h2>
                            <p style="margin: 0; color: #888; font-size: 14px;">{indicator.get('description', '')}</p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

    # 指标说明
    st.markdown("---")
    st.caption("""
    **指标说明**:
    - RSI: 相对强弱指标，>70超买，<30超卖
    - ROE: 净资产收益率，>15%优秀
    - 营收增长率: 同比增长，>20%高增长
    - 北向资金: 外资流向，持续流入为利好信号
    """)
