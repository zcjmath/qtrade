# 前端主题快速参考

## 🎨 颜色速查表

### 主要颜色
```
主背景:   #F5F7FA  (浅灰白)
卡片背景: #FFFFFF  (纯白)
主色调:   #0084FF  (蓝色)
文字主色: #2C3E50  (深灰)
文字次色: #546E7A  (中灰)
边框色:   #E0E0E0  (浅灰)
```

### 信号颜色
```
买入: #E53935  (红色)
持有: #FB8C00  (橙色)
卖出: #43A047  (绿色)
```

### 提示框颜色
```
成功: #E8F5E9 / #2E7D32
警告: #FFF3E0 / #E65100
错误: #FFEBEE / #C62828
信息: #E3F2FD / #1565C0
```

## 🔧 快速验证

### 检查主题配置
```bash
cd frontend
python3 verify_theme.py
```

### 预期输出
```
[OK] Using Light Theme Configuration
[OK] Light background
[OK] Blue headings
[OK] White cards
[SUCCESS] Theme configuration verified!
```

## 📝 CSS类名参考

### 组件样式
```css
.stApp          - 主应用容器
.stButton       - 按钮
.stSelectbox    - 下拉选择框
.stSlider       - 滑块
.stDataFrame    - 数据表格
.stAlert        - 提示框
.stMetric       - 指标卡片
```

### 自定义类
```css
.dataframe      - Pandas表格
.dataframe th   - 表格表头
.dataframe td   - 表格单元格
```

## 🎯 设计原则

1. **可读性优先**
   - 文字对比度 ≥ 4.5:1 (AA级)
   - 关键文字 ≥ 7:1 (AAA级)

2. **层次分明**
   - 背景 → 卡片 → 内容
   - 使用阴影增加深度

3. **交互友好**
   - 悬停效果
   - 点击反馈
   - 过渡动画

4. **一致性**
   - 统一色调
   - 统一间距
   - 统一圆角

## 📦 文件位置

```
frontend/
├── styles/
│   └── theme.py           # 主题配置文件 ⭐
├── verify_theme.py        # 验证脚本
├── THEME_UPDATE.md        # 详细文档
└── QUICK_REFERENCE.md     # 本文件
```

## 🔍 常见问题

### Q: 如何修改主色调？
A: 编辑 `styles/theme.py` 中的 `accent_cyan` 值

### Q: 如何调整背景亮度？
A: 修改 `main_bg` 和 `card_bg` 颜色值

### Q: 如何添加自定义样式？
A: 在 `CUSTOM_CSS` 字符串中添加CSS规则

### Q: 验证失败怎么办？
A: 检查 `theme.py` 文件是否正确保存，运行验证脚本查看具体错误

## 🚀 启动应用

```bash
cd frontend
source venv/bin/activate
streamlit run app.py
```

访问: http://localhost:8501

---
**版本**: v2.0 Light Theme
**更新**: 2025-12-24
