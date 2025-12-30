"""
风险警示组件
VIX>30时显示红色警示条
"""
import streamlit as st


def render_risk_alert(vix_info: dict, threshold: float = 30.0):
    """
    渲染VIX风险警示条

    Args:
        vix_info: VIX信息字典
        threshold: 风险阈值
    """
    vix_value = vix_info.get("vix_value", 25.0)
    status = vix_info.get("status", "normal")
    message = vix_info.get("message", "")

    if status == "danger":
        st.error(message)
    elif status == "warning":
        st.warning(message)
    else:
        st.success(message)
