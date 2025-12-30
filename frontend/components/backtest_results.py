"""
回测结果展示组件
"""
import streamlit as st
import pandas as pd
from typing import Dict, List


def render_backtest_results(result: Dict):
    """
    渲染回测结果

    参数:
        result: 回测结果字典
    """
    if not result:
        st.info("📊 等待回测结果...")
        return

    # 检查是否有交易数据
    if result.get("total_trades", 0) == 0:
        st.warning("⚠️ " + result.get("message", "未找到符合条件的交易信号"))
        return

    st.success("✅ 回测完成!")

    # 1. 核心指标卡片
    st.markdown("### 📊 核心指标")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        win_rate = result.get("win_rate", 0)
        delta_color = "normal" if win_rate >= 55 else "inverse"
        st.metric(
            label="胜率",
            value=f"{win_rate}%",
            delta=f"{'达标' if win_rate >= 55 else '未达标'} (目标>55%)",
            delta_color=delta_color
        )

    with col2:
        total_return = result.get("total_return", 0)
        st.metric(
            label="总收益率",
            value=f"{total_return}%",
            delta=f"{'盈利' if total_return > 0 else '亏损'}",
            delta_color="normal" if total_return > 0 else "inverse"
        )

    with col3:
        sharpe_ratio = result.get("sharpe_ratio", 0)
        delta_color = "normal" if sharpe_ratio >= 1.0 else "off"
        st.metric(
            label="夏普比率",
            value=f"{sharpe_ratio}",
            delta=f"{'优秀' if sharpe_ratio >= 1.5 else '良好' if sharpe_ratio >= 1.0 else '一般'}",
            delta_color=delta_color
        )

    with col4:
        max_drawdown = result.get("max_drawdown", 0)
        delta_color = "normal" if max_drawdown <= 20 else "inverse"
        st.metric(
            label="最大回撤",
            value=f"{max_drawdown}%",
            delta=f"{'可控' if max_drawdown <= 20 else '偏高'}",
            delta_color=delta_color
        )

    st.markdown("---")

    # 2. 详细统计
    st.markdown("### 📈 详细统计")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**交易统计**")
        stats_data = {
            "指标": [
                "总交易次数",
                "盈利交易",
                "亏损交易",
                "年化收益率"
            ],
            "数值": [
                f"{result.get('total_trades', 0)} 次",
                f"{result.get('winning_trades', 0)} 次",
                f"{result.get('losing_trades', 0)} 次",
                f"{result.get('annual_return', 0)}%"
            ]
        }
        st.dataframe(
            pd.DataFrame(stats_data),
            hide_index=True,
            use_container_width=True
        )

    with col2:
        st.markdown("**风险指标**")
        risk_data = {
            "指标": [
                "平均收益率",
                "收益标准差",
                "最大单笔收益",
                "最大单笔损失"
            ],
            "数值": [
                f"{result.get('avg_return', 0)}%",
                f"{result.get('return_std', 0)}%",
                f"{result.get('max_win', 0)}%",
                f"{result.get('max_loss', 0)}%"
            ]
        }
        st.dataframe(
            pd.DataFrame(risk_data),
            hide_index=True,
            use_container_width=True
        )

    st.markdown("---")

    # 3. 交易记录样本
    trades = result.get("trades", [])
    if trades:
        st.markdown("### 📋 交易记录样本 (前20条)")

        # 转换为DataFrame
        trades_df = pd.DataFrame(trades)

        # 格式化数据
        if not trades_df.empty:
            # 添加收益颜色标记
            def color_return(val):
                if val > 0:
                    return f"🟢 {val:.2f}%"
                elif val < 0:
                    return f"🔴 {val:.2f}%"
                else:
                    return f"⚪ {val:.2f}%"

            # 格式化日期
            trades_df['signal_date'] = pd.to_datetime(trades_df['signal_date']).dt.strftime('%Y-%m-%d')
            trades_df['buy_date'] = pd.to_datetime(trades_df['buy_date']).dt.strftime('%Y-%m-%d')
            trades_df['sell_date'] = pd.to_datetime(trades_df['sell_date']).dt.strftime('%Y-%m-%d')

            # 格式化价格
            trades_df['buy_price'] = trades_df['buy_price'].apply(lambda x: f"¥{x:.2f}")
            trades_df['sell_price'] = trades_df['sell_price'].apply(lambda x: f"¥{x:.2f}")

            # 格式化收益率
            trades_df['return_display'] = (trades_df['return_pct'] * 100).apply(color_return)

            # 格式化信号值
            trades_df['signal_display'] = trades_df['combined_signal'].apply(lambda x: f"{x:.2f}")

            # 选择要显示的列
            display_df = trades_df[[
                'stock_code',
                'signal_date',
                'buy_date',
                'buy_price',
                'sell_date',
                'sell_price',
                'return_display',
                'signal_display',
                'holding_days'
            ]]

            # 重命名列
            display_df.columns = [
                '股票代码',
                '信号日期',
                '买入日期',
                '买入价',
                '卖出日期',
                '卖出价',
                '收益率',
                '信号值',
                '持仓天数'
            ]

            st.dataframe(
                display_df,
                hide_index=True,
                use_container_width=True
            )

    # 4. 策略评估
    st.markdown("---")
    st.markdown("### 💡 策略评估")

    win_rate = result.get("win_rate", 0)
    sharpe = result.get("sharpe_ratio", 0)
    max_dd = result.get("max_drawdown", 0)

    # 综合评分
    score = 0
    if win_rate >= 55:
        score += 30
    elif win_rate >= 50:
        score += 20
    else:
        score += 10

    if sharpe >= 1.5:
        score += 30
    elif sharpe >= 1.0:
        score += 20
    else:
        score += 10

    if max_dd <= 15:
        score += 40
    elif max_dd <= 25:
        score += 25
    else:
        score += 10

    # 显示评估结果
    if score >= 80:
        st.success(f"🎉 策略表现优秀! (综合评分: {score}/100)")
        st.markdown("""
        **建议**: 策略表现良好,胜率、收益和风险控制均达标。可以考虑:
        - 在实盘中小仓位测试
        - 持续监控实际表现
        - 根据市场变化调整参数
        """)
    elif score >= 60:
        st.info(f"👍 策略表现良好 (综合评分: {score}/100)")
        st.markdown("""
        **建议**: 策略有一定可行性,但仍有优化空间。建议:
        - 尝试调整信号阈值和持仓天数
        - 增加更多股票样本测试
        - 关注风险控制指标
        """)
    else:
        st.warning(f"⚠️ 策略需要优化 (综合评分: {score}/100)")
        st.markdown("""
        **建议**: 当前策略表现未达预期。建议:
        - 重新审视信号计算逻辑
        - 调整策略参数(阈值、持仓期)
        - 考虑增加止损止盈机制
        - 扩大回测时间范围和股票样本
        """)


def render_comparison_chart(results: List[Dict]):
    """
    渲染多次回测结果对比图表

    参数:
        results: 多个回测结果的列表
    """
    if not results or len(results) < 2:
        return

    st.markdown("### 📊 回测结果对比")

    # 提取对比数据
    comparison_data = {
        "回测ID": [f"回测{i+1}" for i in range(len(results))],
        "胜率(%)": [r.get("win_rate", 0) for r in results],
        "总收益(%)": [r.get("total_return", 0) for r in results],
        "夏普比率": [r.get("sharpe_ratio", 0) for r in results],
        "最大回撤(%)": [r.get("max_drawdown", 0) for r in results]
    }

    df = pd.DataFrame(comparison_data)
    st.dataframe(df, hide_index=True, use_container_width=True)
