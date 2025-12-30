"""
交易信号计算服务
实现RSI、量能、情绪分析等指标计算
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from datetime import date, timedelta
import numpy as np

from ..models.daily_data import DailyData
from ..models.news import News
from ..models.signal import Signal, RecommendationMapper, RecommendationEnum
from ..core.logging_config import data_logger
from ..services.news_service import NewsService


class SignalService:
    """交易信号计算服务类"""

    def __init__(self, db: Session):
        self.db = db

    def calculate_rsi(self, stock_code: str, period: int = 14) -> float:
        """
        计算RSI指标（相对强弱指标）

        Args:
            stock_code: 股票代码
            period: RSI周期，默认14日

        Returns:
            float: RSI权重分数 (0-1)
        """
        # 获取最近 period+1 天的日线数据
        end_date = date.today()
        start_date = end_date - timedelta(days=period * 2)  # 多取一些以确保有足够数据

        daily_data = self.db.query(DailyData).filter(
            DailyData.stock_code == stock_code,
            DailyData.trade_date >= start_date,
            DailyData.trade_date <= end_date
        ).order_by(DailyData.trade_date.asc()).all()

        if len(daily_data) < period + 1:
            data_logger.warning(f"{stock_code} 数据不足，无法计算RSI")
            return 0.5  # 数据不足，返回中性值

        # 计算价格变化
        closes = [float(d.close_price) for d in daily_data]
        changes = [closes[i] - closes[i-1] for i in range(1, len(closes))]

        # 计算平均涨幅和平均跌幅
        gains = [c if c > 0 else 0 for c in changes[-period:]]
        losses = [-c if c < 0 else 0 for c in changes[-period:]]

        avg_gain = sum(gains) / period
        avg_loss = sum(losses) / period

        if avg_loss == 0:
            rsi = 100
        else:
            rs = avg_gain / avg_loss
            rsi = 100 - (100 / (1 + rs))

        # 将RSI转换为0-1权重
        # RSI > 70: 超买，权重低 (看空)
        # RSI < 30: 超卖，权重高 (看多)
        # RSI 30-70: 正常范围
        if rsi <= 30:
            weight = 1.0  # 超卖，强买入信号
        elif rsi >= 70:
            weight = 0.0  # 超买，卖出信号
        else:
            # 线性映射: 30-70 -> 1.0-0.0
            weight = 1.0 - (rsi - 30) / 40

        data_logger.info(f"{stock_code} RSI={rsi:.2f}, 权重={weight:.2f}")
        return weight

    def calculate_volume_surge(self, stock_code: str, lookback: int = 20) -> bool:
        """
        检测量能突增（成交量 > 150%均量）

        Args:
            stock_code: 股票代码
            lookback: 回看天数，默认20日

        Returns:
            bool: 是否出现量能突增
        """
        end_date = date.today()
        start_date = end_date - timedelta(days=lookback * 2)

        daily_data = self.db.query(DailyData).filter(
            DailyData.stock_code == stock_code,
            DailyData.trade_date >= start_date,
            DailyData.trade_date <= end_date
        ).order_by(DailyData.trade_date.desc()).limit(lookback + 1).all()

        if len(daily_data) < lookback + 1:
            data_logger.warning(f"{stock_code} 数据不足，无法检测量能突增")
            return False

        # 最近一天的成交量
        latest_volume = float(daily_data[0].volume) if daily_data[0].volume else 0

        # 过去lookback天的平均成交量
        avg_volume = np.mean([float(d.volume) for d in daily_data[1:] if d.volume])

        if avg_volume == 0:
            return False

        # 判断是否突增
        surge_ratio = latest_volume / avg_volume
        is_surge = surge_ratio > 1.5

        data_logger.info(
            f"{stock_code} 成交量: 最新={latest_volume}, "
            f"均量={avg_volume:.0f}, 比例={surge_ratio:.2f}, 突增={is_surge}"
        )

        return is_surge

    def calculate_short_signal(
        self,
        stock_code: str,
        calculation_date: Optional[date] = None
    ) -> float:
        """
        计算短期信号（0-3个月）

        公式: short_signal = RSI权重 * 0.6 + 情绪得分 * 0.4

        Args:
            stock_code: 股票代码
            calculation_date: 计算日期，默认今日

        Returns:
            float: 短期信号值 (0-1)
        """
        if not calculation_date:
            calculation_date = date.today()

        # 1. 计算RSI权重
        rsi_weight = self.calculate_rsi(stock_code)

        # 2. 获取最近30天的新闻
        from ..services.data_service import DataService
        data_service = DataService(self.db)
        news_list = data_service.fetch_news_data(stock_code, days=30)

        # 3. 计算新闻情绪得分
        sentiment_score = NewsService.analyze_news_list(news_list)

        # 4. 检测量能突增（作为加成）
        volume_surge = self.calculate_volume_surge(stock_code)
        volume_bonus = 0.1 if volume_surge else 0.0

        # 5. 计算短期信号
        short_signal = rsi_weight * 0.6 + sentiment_score * 0.4 + volume_bonus

        # 确保在0-1范围内
        short_signal = max(0.0, min(1.0, short_signal))

        data_logger.info(
            f"{stock_code} 短期信号计算: RSI权重={rsi_weight:.2f}, "
            f"情绪得分={sentiment_score:.2f}, 量能突增={volume_surge}, "
            f"最终信号={short_signal:.2f}"
        )

        return short_signal

    def calculate_combined_signal(
        self,
        short_signal: float,
        mid_signal: Optional[float] = None,
        long_signal: Optional[float] = None
    ) -> float:
        """
        计算综合信号

        公式: combined_signal = short*0.4 + mid*0.3 + long*0.3

        Args:
            short_signal: 短期信号值
            mid_signal: 中期信号值（可选）
            long_signal: 长期信号值（可选）

        Returns:
            float: 综合信号值 (0-1)
        """
        # 如果中长期信号缺失，使用短期信号代替
        if mid_signal is None:
            mid_signal = short_signal
        if long_signal is None:
            long_signal = short_signal

        combined = short_signal * 0.4 + mid_signal * 0.3 + long_signal * 0.3

        data_logger.info(
            f"综合信号计算: 短期={short_signal:.2f}, "
            f"中期={mid_signal:.2f}, 长期={long_signal:.2f}, "
            f"综合={combined:.2f}"
        )

        return combined

    def generate_recommendation(self, combined_signal: float) -> RecommendationEnum:
        """
        根据综合信号生成交易建议

        规则:
        - combined_signal > 0.6: 买入
        - 0.3 <= combined_signal <= 0.6: 持有
        - combined_signal < 0.3: 卖出

        Args:
            combined_signal: 综合信号值

        Returns:
            RecommendationEnum: 交易建议枚举
        """
        if combined_signal > 0.6:
            recommendation = RecommendationEnum.BUY
        elif combined_signal < 0.3:
            recommendation = RecommendationEnum.SELL
        else:
            recommendation = RecommendationEnum.HOLD

        data_logger.info(
            f"生成交易建议: 综合信号={combined_signal:.2f}, "
            f"建议={recommendation.value}"
        )

        return recommendation

    def save_signal(
        self,
        stock_code: str,
        signal_date: date,
        short_signal: float,
        mid_signal: Optional[float] = None,
        long_signal: Optional[float] = None,
        combined_signal: Optional[float] = None,
        recommendation: Optional[RecommendationEnum] = None
    ) -> Signal:
        """
        保存计算的信号到数据库

        Args:
            stock_code: 股票代码
            signal_date: 信号日期
            short_signal: 短期信号值
            mid_signal: 中期信号值
            long_signal: 长期信号值
            combined_signal: 综合信号值
            recommendation: 交易建议

        Returns:
            Signal: 保存的信号对象
        """
        # 如果未提供综合信号，自动计算
        if combined_signal is None:
            combined_signal = self.calculate_combined_signal(
                short_signal, mid_signal, long_signal
            )

        # 如果未提供交易建议，自动生成
        if recommendation is None:
            recommendation = self.generate_recommendation(combined_signal)

        # 检查是否已存在当天的信号
        existing_signal = self.db.query(Signal).filter(
            Signal.stock_code == stock_code,
            Signal.signal_date == signal_date
        ).first()

        if existing_signal:
            # 更新现有信号
            existing_signal.short_signal = short_signal
            existing_signal.mid_signal = mid_signal
            existing_signal.long_signal = long_signal
            existing_signal.combined_signal = combined_signal
            existing_signal.recommendation = RecommendationMapper.to_db(recommendation)
            signal = existing_signal
            data_logger.info(f"更新{stock_code}的信号记录")
        else:
            # 创建新信号
            signal = Signal(
                stock_code=stock_code,
                signal_date=signal_date,
                short_signal=short_signal,
                mid_signal=mid_signal,
                long_signal=long_signal,
                combined_signal=combined_signal,
                recommendation=RecommendationMapper.to_db(recommendation)
            )
            self.db.add(signal)
            data_logger.info(f"创建{stock_code}的新信号记录")

        self.db.commit()
        self.db.refresh(signal)

        return signal

    def calculate_and_save_signal(
        self,
        stock_code: str,
        calculation_date: Optional[date] = None
    ) -> Signal:
        """
        计算并保存股票信号（短期+中期+长期）

        Args:
            stock_code: 股票代码
            calculation_date: 计算日期，默认今日

        Returns:
            Signal: 保存的信号对象
        """
        if not calculation_date:
            calculation_date = date.today()

        # 计算短期信号
        short_signal = self.calculate_short_signal(stock_code, calculation_date)

        # 计算中期信号
        mid_signal = self.calculate_mid_signal(stock_code, calculation_date)

        # 计算长期信号
        long_signal = self.calculate_long_signal(stock_code, calculation_date)

        # 保存信号（会自动计算综合信号和交易建议）
        signal = self.save_signal(
            stock_code=stock_code,
            signal_date=calculation_date,
            short_signal=short_signal,
            mid_signal=mid_signal,
            long_signal=long_signal
        )

        data_logger.info(
            f"{stock_code} 信号计算完成: 短期={short_signal:.2f}, 中期={mid_signal:.2f}, "
            f"长期={long_signal:.2f}, 综合={signal.combined_signal:.2f}, "
            f"建议={signal.get_recommendation_enum().value}"
        )

        return signal

    def calculate_roe_score(self, roe: float) -> float:
        """
        计算ROE得分

        Args:
            roe: ROE值（百分比）

        Returns:
            float: ROE得分 (0-1)
        """
        if roe is None:
            return 0.5

        # ROE > 15% 得分1，否则归一化
        if roe >= 15:
            return 1.0
        elif roe <= 0:
            return 0.0
        else:
            # 线性映射 0-15 到 0-1
            return roe / 15.0

    def calculate_revenue_growth_score(self, revenue_growth: float) -> float:
        """
        计算营收增长率得分

        Args:
            revenue_growth: 营收增长率（百分比）

        Returns:
            float: 营收增长率得分 (0-1)
        """
        if revenue_growth is None:
            return 0.5

        # 营收增速 > 20% 得分1，否则归一化
        if revenue_growth >= 20:
            return 1.0
        elif revenue_growth <= -10:
            return 0.0
        else:
            # 线性映射 -10 到 20 到 0-1
            return (revenue_growth + 10) / 30.0

    def calculate_industry_prosperity(self, industry_name: str) -> float:
        """
        计算行业景气度得分

        Args:
            industry_name: 行业名称

        Returns:
            float: 行业景气度得分 (0-1)
        """
        from ..services.data_service import DataService

        try:
            # 获取行业指数近30日数据
            data_service = DataService(self.db, self.config)
            index_data = data_service.fetch_industry_index(industry_name, days=30)

            if not index_data or len(index_data) < 2:
                return 0.5

            # 计算近30日涨跌幅
            latest_value = index_data[0]['index_value']
            earliest_value = index_data[-1]['index_value']
            change_pct = ((latest_value - earliest_value) / earliest_value) * 100

            # 行业指数近30日涨幅 > 5% 得分1，否则归一化
            if change_pct >= 5:
                return 1.0
            elif change_pct <= -5:
                return 0.0
            else:
                # 线性映射 -5 到 5 到 0-1
                return (change_pct + 5) / 10.0

        except Exception as e:
            data_logger.warning(f"计算行业景气度失败: {e}")
            return 0.5

    def calculate_mid_signal(
        self,
        stock_code: str,
        calculation_date: Optional[date] = None
    ) -> float:
        """
        计算中期信号（3-12个月）
        公式: mid_signal = ROE*0.4 + 营收增速*0.3 + 行业景气度*0.3

        Args:
            stock_code: 股票代码
            calculation_date: 计算日期，默认今日

        Returns:
            float: 中期信号值 (0-1)
        """
        from ..services.data_service import DataService
        from ..models.stock import Stock

        if not calculation_date:
            calculation_date = date.today()

        data_logger.info(f"开始计算{stock_code}的中期信号")

        try:
            data_service = DataService(self.db, self.config)

            # 获取基本面数据
            fundamentals = data_service.fetch_fundamentals(stock_code)
            if not fundamentals:
                data_logger.warning(f"{stock_code}无基本面数据，使用默认值")
                return 0.5

            # 获取股票行业信息
            stock = self.db.query(Stock).filter(Stock.stock_code == stock_code).first()
            industry = stock.industry if stock else None

            # 计算各项得分
            roe_score = self.calculate_roe_score(fundamentals.get('roe'))
            revenue_score = self.calculate_revenue_growth_score(fundamentals.get('revenue_growth'))

            # 计算行业景气度
            if industry:
                industry_score = self.calculate_industry_prosperity(industry)
            else:
                industry_score = 0.5

            # 加权计算中期信号
            mid_signal = (
                roe_score * 0.4 +
                revenue_score * 0.3 +
                industry_score * 0.3
            )

            data_logger.info(
                f"{stock_code}中期信号计算完成: ROE得分={roe_score:.2f}, "
                f"营收得分={revenue_score:.2f}, 行业得分={industry_score:.2f}, "
                f"中期信号={mid_signal:.2f}"
            )

            return round(mid_signal, 2)

        except Exception as e:
            data_logger.error(f"计算{stock_code}中期信号失败: {e}")
            return 0.5

    def calculate_patent_score(self, patent_count: int) -> float:
        """
        计算专利得分

        Args:
            patent_count: 专利数量

        Returns:
            float: 专利得分 (0-1)
        """
        if patent_count is None:
            return 0.5

        # 专利 > 100 得分1，否则归一化
        if patent_count >= 100:
            return 1.0
        elif patent_count <= 0:
            return 0.0
        else:
            # 线性映射 0-100 到 0-1
            return patent_count / 100.0

    def calculate_rd_score(self, rd_expense_ratio: float) -> float:
        """
        计算研发费用占比得分

        Args:
            rd_expense_ratio: 研发费用占营收比(%)

        Returns:
            float: 研发得分 (0-1)
        """
        if rd_expense_ratio is None:
            return 0.5

        # 研发费用占比 > 5% 得分1，否则归一化
        if rd_expense_ratio >= 5.0:
            return 1.0
        elif rd_expense_ratio <= 0:
            return 0.0
        else:
            # 线性映射 0-5 到 0-1
            return rd_expense_ratio / 5.0

    def calculate_esg_score_normalized(self, esg_score: float) -> float:
        """
        归一化ESG评分

        Args:
            esg_score: ESG评分 (0-100)

        Returns:
            float: 归一化ESG得分 (0-1)
        """
        if esg_score is None:
            return 0.5

        # ESG > 70 得分1，否则归一化到0-1
        if esg_score >= 70:
            return 1.0
        elif esg_score <= 30:
            return 0.0
        else:
            # 线性映射 30-70 到 0-1
            return (esg_score - 30) / 40.0

    def calculate_long_signal(
        self,
        stock_code: str,
        calculation_date: Optional[date] = None
    ) -> float:
        """
        计算长期信号（1年以上）
        公式: long_signal = 专利*0.3 + 研发*0.4 + ESG*0.3

        Args:
            stock_code: 股票代码
            calculation_date: 计算日期，默认今日

        Returns:
            float: 长期信号值 (0-1)
        """
        from ..services.data_service import DataService

        if not calculation_date:
            calculation_date = date.today()

        data_logger.info(f"开始计算{stock_code}的长期信号")

        try:
            data_service = DataService(self.db, self.config)

            # 获取专利数据
            patent_count = data_service.fetch_patent_data(stock_code)

            # 获取研发费用占比
            rd_ratio = data_service.fetch_rd_data(stock_code)

            # 获取ESG评分
            esg_score = data_service.fetch_esg_score(stock_code)

            # 计算各项得分
            patent_score = self.calculate_patent_score(patent_count)
            rd_score = self.calculate_rd_score(rd_ratio)
            esg_score_norm = self.calculate_esg_score_normalized(esg_score)

            # 加权计算长期信号
            long_signal = (
                patent_score * 0.3 +
                rd_score * 0.4 +
                esg_score_norm * 0.3
            )

            data_logger.info(
                f"{stock_code}长期信号计算完成: 专利得分={patent_score:.2f} (数量={patent_count}), "
                f"研发得分={rd_score:.2f} (占比={rd_ratio:.2f}%), "
                f"ESG得分={esg_score_norm:.2f} (评分={esg_score:.1f}), "
                f"长期信号={long_signal:.2f}"
            )

            return round(long_signal, 2)

        except Exception as e:
            data_logger.error(f"计算{stock_code}长期信号失败: {e}")
            return 0.5

    def calculate_combined_signal(
        self,
        short_signal: Optional[float],
        mid_signal: Optional[float],
        long_signal: Optional[float]
    ) -> float:
        """
        计算综合信号
        公式: combined_signal = short*0.4 + mid*0.3 + long*0.3

        Args:
            short_signal: 短期信号
            mid_signal: 中期信号
            long_signal: 长期信号

        Returns:
            float: 综合信号值 (0-1)
        """
        # 处理None值，使用0.5作为默认值
        short = short_signal if short_signal is not None else 0.5
        mid = mid_signal if mid_signal is not None else 0.5
        long = long_signal if long_signal is not None else 0.5

        # 加权计算
        combined = short * 0.4 + mid * 0.3 + long * 0.3

        return round(combined, 2)

    def generate_recommendation(self, combined_signal: float) -> RecommendationEnum:
        """
        根据综合信号生成交易建议

        Args:
            combined_signal: 综合信号值

        Returns:
            RecommendationEnum: 交易建议
        """
        if combined_signal > 0.6:
            return RecommendationEnum.BUY
        elif combined_signal >= 0.3:
            return RecommendationEnum.HOLD
        else:
            return RecommendationEnum.SELL
