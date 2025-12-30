"""
主题样式配置
定义现代清爽风颜色常量和样式
"""

# 颜色系统 - 优化后的明亮配色
COLORS = {
    # 主背景色 - 改为浅灰白色，更易读
    "main_bg": "#F5F7FA",          # 从深蓝#0A1929改为浅灰
    "card_bg": "#FFFFFF",          # 从深灰#1A2332改为纯白

    # 强调色 - 保持鲜明对比
    "accent_cyan": "#0084FF",      # 更深的蓝色，在浅背景上更清晰
    "accent_orange": "#FF6B35",

    # 信号颜色 - 更适合浅背景
    "buy_red": "#E53935",          # 更鲜艳的红色
    "hold_orange": "#FB8C00",      # 更明亮的橙色
    "sell_green": "#43A047",       # 更深的绿色，对比度更好

    # 文字颜色 - 适配浅背景
    "text_primary": "#2C3E50",     # 从白色改为深灰，便于阅读
    "text_secondary": "#546E7A",   # 从浅灰改为中灰

    # 边框颜色 - 柔和的分隔线
    "border": "#E0E0E0",           # 从深灰改为浅灰

    # 风险警示 - 保持醒目
    "risk_danger": "#E53935",
    "risk_warning": "#FB8C00",
}

# CSS样式 - 优化后的清爽风格
CUSTOM_CSS = """
<style>
    /* 全局样式 - 浅色背景 */
    .stApp {
        background-color: #F5F7FA;
        color: #2C3E50;
    }

    /* 主内容区域 */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    /* 标题样式 - 深蓝色，易读 */
    h1 {
        color: #0084FF !important;
        font-weight: 700;
        margin-bottom: 1rem;
    }

    h2, h3 {
        color: #2C3E50 !important;
        font-weight: 600;
    }

    /* 卡片样式 - 白色卡片效果 */
    div[data-testid="stVerticalBlock"] > div {
        background-color: #FFFFFF;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
        margin-bottom: 1rem;
    }

    /* 表格样式 - 清晰的白色表格 */
    .dataframe {
        background-color: #FFFFFF !important;
        border: 1px solid #E0E0E0;
        border-radius: 8px;
        overflow: hidden;
    }

    .dataframe th {
        background-color: #0084FF !important;
        color: #FFFFFF !important;
        font-weight: 600;
        padding: 12px 8px !important;
        text-align: center !important;
    }

    .dataframe td {
        color: #2C3E50 !important;
        padding: 10px 8px !important;
        border-bottom: 1px solid #F5F7FA;
    }

    .dataframe tr:hover {
        background-color: #F8F9FA !important;
    }

    /* 按钮样式 - 蓝色主色调 */
    .stButton > button {
        background-color: #0084FF;
        color: #FFFFFF;
        font-weight: 600;
        border-radius: 8px;
        border: none;
        padding: 0.6rem 1.5rem;
        transition: all 0.3s ease;
        box-shadow: 0 2px 4px rgba(0, 132, 255, 0.2);
    }

    .stButton > button:hover {
        background-color: #0066CC;
        box-shadow: 0 4px 8px rgba(0, 132, 255, 0.3);
        transform: translateY(-1px);
    }

    /* 滑块样式 */
    .stSlider > div > div > div {
        color: #0084FF !important;
    }

    .stSlider [data-baseweb="slider"] {
        background-color: #E0E0E0;
    }

    /* 选择框样式 - 白色背景 */
    .stSelectbox > div > div {
        background-color: #FFFFFF;
        border: 1px solid #E0E0E0;
        border-radius: 8px;
    }

    .stSelectbox label {
        color: #2C3E50 !important;
        font-weight: 500;
    }

    /* 输入框样式 */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input {
        background-color: #FFFFFF;
        border: 1px solid #E0E0E0;
        border-radius: 8px;
        color: #2C3E50;
    }

    /* 信息框样式 - 柔和的颜色 */
    .stAlert {
        border-radius: 8px;
        border: none;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
    }

    /* 成功提示 */
    .stSuccess {
        background-color: #E8F5E9;
        color: #2E7D32;
    }

    /* 警告提示 */
    .stWarning {
        background-color: #FFF3E0;
        color: #E65100;
    }

    /* 错误提示 */
    .stError {
        background-color: #FFEBEE;
        color: #C62828;
    }

    /* 信息提示 */
    .stInfo {
        background-color: #E3F2FD;
        color: #1565C0;
    }

    /* 分割线样式 */
    hr {
        border-color: #E0E0E0;
        margin: 1.5rem 0;
    }

    /* 侧边栏样式 */
    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E0E0E0;
    }

    [data-testid="stSidebar"] .stMarkdown {
        color: #2C3E50;
    }

    /* Expander样式 */
    .streamlit-expanderHeader {
        background-color: #F8F9FA;
        border-radius: 8px;
        font-weight: 600;
        color: #2C3E50;
    }

    /* Metric组件样式 */
    [data-testid="stMetricValue"] {
        color: #0084FF !important;
        font-weight: 700;
    }

    [data-testid="stMetricLabel"] {
        color: #546E7A !important;
    }

    /* 图表容器 */
    .element-container {
        background-color: transparent;
    }

    /* Caption文字 */
    .stCaption {
        color: #78909C !important;
    }

    /* 标签样式 */
    label {
        color: #2C3E50 !important;
        font-weight: 500;
    }

    /* 筛选面板优化 */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white !important;
        border-radius: 10px;
        padding: 1rem;
        font-weight: 600;
        font-size: 1.1rem;
        box-shadow: 0 4px 6px rgba(102, 126, 234, 0.2);
        transition: all 0.3s ease;
    }

    .streamlit-expanderHeader:hover {
        box-shadow: 0 6px 12px rgba(102, 126, 234, 0.3);
        transform: translateY(-2px);
    }

    .streamlit-expanderHeader svg {
        fill: white !important;
    }

    /* 快速筛选按钮美化 */
    div[data-testid="column"] > div > div > div > button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
        border: 2px solid transparent;
    }

    div[data-testid="column"] > div > div > div > button:hover {
        transform: scale(1.05);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }

    /* 数字输入框美化 */
    .stNumberInput > div > div > input {
        text-align: center;
        font-weight: 600;
        font-size: 1.1rem;
    }

    /* 滑块美化 */
    .stSlider {
        padding: 1rem 0;
    }

    .stSlider > label {
        font-weight: 600;
        font-size: 1rem;
        margin-bottom: 0.5rem;
    }

    /* Metric卡片美化 */
    [data-testid="stMetricValue"] {
        font-size: 1.8rem;
    }

    div[data-testid="metric-container"] {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
        transition: all 0.3s ease;
    }

    div[data-testid="metric-container"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
    }

    /* Caption文字美化 */
    .stCaption {
        font-size: 0.85rem;
        font-weight: 500;
        margin-top: 0.5rem;
    }

    /* Divider美化 */
    hr {
        margin: 2rem 0;
        border: 0;
        height: 2px;
        background: linear-gradient(to right, transparent, #E0E0E0, transparent);
    }

    /* 筛选提示框美化 */
    .stInfo {
        background: linear-gradient(135deg, #E3F2FD 0%, #BBDEFB 100%);
        border-left: 4px solid #0084FF;
        padding: 1rem;
        border-radius: 8px;
        font-weight: 500;
    }

    /* Warning框美化 */
    .stWarning {
        background: linear-gradient(135deg, #FFF3E0 0%, #FFE0B2 100%);
        border-left: 4px solid #FB8C00;
        padding: 1rem;
        border-radius: 8px;
        font-weight: 500;
    }
</style>
"""


def get_recommendation_color(recommendation: str) -> str:
    """
    根据交易建议返回颜色

    Args:
        recommendation: 交易建议

    Returns:
        str: 颜色值
    """
    color_map = {
        "买入": COLORS["buy_red"],
        "持有": COLORS["hold_orange"],
        "卖出": COLORS["sell_green"],
    }
    return color_map.get(recommendation, COLORS["text_secondary"])


def format_signal_value(value: float) -> str:
    """
    格式化信号值显示

    Args:
        value: 信号值

    Returns:
        str: 格式化后的字符串
    """
    if value is None:
        return "-"
    return f"{value:.2f}"
