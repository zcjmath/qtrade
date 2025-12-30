"""
新闻Tab组件
显示新闻列表，标注情绪标签颜色
"""
import streamlit as st
from typing import List


def render_news_tab(news_list: List[dict]):
    """
    渲染新闻Tab

    Args:
        news_list: 新闻列表，每项包含title, publish_time, sentiment_label, sentiment_score, content
    """
    if not news_list:
        st.info("💡 暂无新闻数据")
        return

    st.markdown("### 📰 相关新闻 (最近5条)")

    for i, news in enumerate(news_list, 1):
        # 情绪标签颜色映射
        sentiment_label = news.get('sentiment_label', '中性')
        sentiment_colors = {
            '利好': '🟢',
            '中性': '⚪',
            '利空': '🔴'
        }
        emoji = sentiment_colors.get(sentiment_label, '⚪')

        # 新闻卡片
        with st.expander(f"{emoji} {news.get('title', '无标题')}", expanded=(i == 1)):
            col1, col2, col3 = st.columns([2, 1, 1])

            with col1:
                st.caption(f"发布时间: {news.get('publish_time', '')}")

            with col2:
                # 情绪标签
                label_color_map = {
                    '利好': 'green',
                    '中性': 'gray',
                    '利空': 'red'
                }
                color = label_color_map.get(sentiment_label, 'gray')
                st.markdown(f"<span style='color:{color}; font-weight:bold;'>情绪: {sentiment_label}</span>", unsafe_allow_html=True)

            with col3:
                # 情绪得分
                score = news.get('sentiment_score', 0.5)
                st.caption(f"得分: {score:.2f}")

            # 新闻内容
            content = news.get('content', '暂无内容')
            if content and content != '暂无内容':
                st.markdown(content[:200] + "..." if len(content) > 200 else content)
            else:
                st.caption("暂无详细内容")

            st.markdown("---")
