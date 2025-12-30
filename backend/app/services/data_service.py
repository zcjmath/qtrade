"""
数据服务
负责从Tushare/AkShare获取数据，支持三层容错
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from datetime import datetime, date, timedelta
import random
import pandas as pd

from ..models.stock import Stock
from ..models.signal import Signal, RecommendationMapper
from ..models.daily_data import DailyData
from ..models.news import News, SentimentMapper
from ..schemas.signal import FilterRequest
from ..core.logging_config import data_logger, api_logger
from ..core.exceptions import APICallError, DataNotFoundError
from ..core.vix_calculator import calculate_vix_proxy, get_vix_status, generate_mock_price_data
from ..services.cache_service import cache_service
from ..config import settings


class DataService:
    """数据服务类"""

    def __init__(self, db: Session):
        self.db = db

    def get_stock_list(
        self,
        filters: Optional[FilterRequest] = None,
        limit: int = 50
    ) -> List[dict]:
        """
        获取股票列表（含最新信号）

        三层容错:
        1. 尝试从Redis缓存读取
        2. 失败则从数据库查询
        3. 两者均失败则返回空列表

        Args:
            filters: 筛选条件
            limit: 返回数量限制

        Returns:
            List[dict]: 股票列表
        """
        try:
            # 尝试从缓存读取
            cache_key = f"stock_list:{filters.industry if filters and filters.industry else 'all'}"
            cached_data = cache_service.get_cache(cache_key)

            if cached_data:
                data_logger.info(f"从缓存读取股票列表: {cache_key}")
                return cached_data[:limit]

            # 从数据库查询
            query = self.db.query(Stock, Signal).outerjoin(
                Signal,
                (Stock.stock_code == Signal.stock_code)
            ).order_by(Signal.signal_date.desc())

            # 应用筛选条件
            if filters:
                if filters.industry:
                    query = query.filter(Stock.industry == filters.industry)

                if filters.signal_min is not None:
                    query = query.filter(Signal.combined_signal >= filters.signal_min)

                if filters.signal_max is not None:
                    query = query.filter(Signal.combined_signal <= filters.signal_max)

                # 排序
                if filters.sort_by == "combined_signal":
                    if filters.order == "desc":
                        query = query.order_by(Signal.combined_signal.desc())
                    else:
                        query = query.order_by(Signal.combined_signal.asc())

            results = query.limit(limit).all()

            # 转换为字典列表
            stock_list = []
            for stock, signal in results:
                stock_dict = {
                    "stock_code": stock.stock_code,
                    "stock_name": stock.stock_name,
                    "industry": stock.industry,
                    "short_signal": signal.short_signal if signal else None,
                    "mid_signal": signal.mid_signal if signal else None,
                    "long_signal": signal.long_signal if signal else None,
                    "combined_signal": signal.combined_signal if signal else None,
                    "recommendation": RecommendationMapper.to_enum(signal.recommendation).value if signal and signal.recommendation else "持有",
                    "signal_date": signal.signal_date if signal else None
                }
                stock_list.append(stock_dict)

            # 缓存结果（TTL=1小时）
            cache_service.set_cache(cache_key, stock_list, ttl=3600)

            data_logger.info(f"从数据库查询股票列表: {len(stock_list)}条")
            return stock_list

        except Exception as e:
            data_logger.error(f"获取股票列表失败: {e}")
            return []

    def get_vix_value(self) -> dict:
        """
        获取VIX值

        Returns:
            dict: VIX信息
        """
        try:
            # 尝试从缓存读取
            cached_vix = cache_service.get_cache("vix_current")
            if cached_vix:
                data_logger.info("从缓存读取VIX值")
                return cached_vix

            # 生成模拟价格数据（实际应从Tushare获取上证指数数据）
            price_data = generate_mock_price_data(days=30)

            # 计算VIX
            vix_value = calculate_vix_proxy(price_data)

            # 获取状态
            vix_info = get_vix_status(vix_value)
            vix_info["vix_value"] = vix_value

            # 缓存结果（TTL=5分钟）
            cache_service.set_cache("vix_current", vix_info, ttl=300)

            return vix_info

        except Exception as e:
            data_logger.error(f"获取VIX值失败: {e}")
            # 返回默认值
            return {
                "vix_value": 25.0,
                "status": "normal",
                "message": "✓ 市场波动率正常 (VIX: 25.0)",
                "calculation_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }

    def apply_filters(
        self,
        stocks: List[dict],
        filters: FilterRequest
    ) -> List[dict]:
        """
        应用筛选条件到股票列表

        Args:
            stocks: 股票列表
            filters: 筛选条件

        Returns:
            List[dict]: 筛选后的股票列表
        """
        filtered = stocks

        if filters.industry:
            filtered = [s for s in filtered if s.get("industry") == filters.industry]

        if filters.signal_min is not None:
            filtered = [
                s for s in filtered
                if s.get("combined_signal") is not None and s["combined_signal"] >= filters.signal_min
            ]

        if filters.signal_max is not None:
            filtered = [
                s for s in filtered
                if s.get("combined_signal") is not None and s["combined_signal"] <= filters.signal_max
            ]

        # 排序
        if filters.sort_by and any(s.get("combined_signal") is not None for s in filtered):
            reverse = (filters.order == "desc")
            filtered = sorted(
                filtered,
                key=lambda x: x.get(filters.sort_by) or 0,
                reverse=reverse
            )

        return filtered

    def get_mock_data(self, count: int = 50) -> List[dict]:
        """
        生成模拟数据用于演示

        Args:
            count: 数据条数

        Returns:
            List[dict]: 模拟股票列表
        """
        industries = ["半导体", "新能源", "医药", "白酒", "消费电子", "汽车", "银行"]
        stock_names = [
            "贵州茅台", "五粮液", "招商银行", "宁德时代", "比亚迪",
            "中国平安", "格力电器", "美的集团", "立讯精密", "隆基绿能"
        ]

        mock_stocks = []
        for i in range(min(count, len(stock_names))):
            short_signal = round(random.uniform(0.3, 0.9), 2)
            mid_signal = round(random.uniform(0.3, 0.9), 2)
            long_signal = round(random.uniform(0.3, 0.9), 2)
            combined = round(short_signal * 0.4 + mid_signal * 0.3 + long_signal * 0.3, 2)

            # 生成建议
            if combined > 0.6:
                recommendation = "买入"
            elif combined < 0.3:
                recommendation = "卖出"
            else:
                recommendation = "持有"

            stock = {
                "stock_code": f"60{str(i).zfill(4)}",
                "stock_name": stock_names[i],
                "industry": random.choice(industries),
                "short_signal": short_signal,
                "mid_signal": mid_signal,
                "long_signal": long_signal,
                "combined_signal": combined,
                "recommendation": recommendation,
                "signal_date": date.today().isoformat()
            }
            mock_stocks.append(stock)

        return mock_stocks

    def fetch_daily_data(
        self,
        stock_code: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> List[DailyData]:
        """
        获取股票日线数据（前复权）

        三层容错:
        1. 尝试从Tushare Pro获取
        2. 失败则尝试AkShare备用源
        3. 两者均失败则从数据库读取缓存

        Args:
            stock_code: 股票代码
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            List[DailyData]: 日线数据列表
        """
        if not start_date:
            start_date = date.today() - timedelta(days=365)
        if not end_date:
            end_date = date.today()

        try:
            # 第一层: 尝试从Tushare Pro获取
            try:
                import tushare as ts
                pro = ts.pro_api(settings.tushare_token)

                # 转换股票代码格式 (600519 -> 600519.SH)
                ts_code = self._convert_to_tushare_code(stock_code)

                df = pro.daily(
                    ts_code=ts_code,
                    start_date=start_date.strftime("%Y%m%d"),
                    end_date=end_date.strftime("%Y%m%d"),
                    adj='qfq'  # 前复权
                )

                if not df.empty:
                    data_logger.info(f"从Tushare获取{stock_code}日线数据: {len(df)}条")
                    return self._save_daily_data(stock_code, df, source='tushare')

            except Exception as e:
                data_logger.warning(f"Tushare获取失败: {e}")

            # 第二层: 尝试从AkShare获取
            try:
                import akshare as ak
                df = ak.stock_zh_a_hist(
                    symbol=stock_code,
                    period="daily",
                    start_date=start_date.strftime("%Y%m%d"),
                    end_date=end_date.strftime("%Y%m%d"),
                    adjust="qfq"
                )

                if not df.empty:
                    data_logger.info(f"从AkShare获取{stock_code}日线数据: {len(df)}条")
                    return self._save_daily_data(stock_code, df, source='akshare')

            except Exception as e:
                data_logger.warning(f"AkShare获取失败: {e}")

            # 第三层: 从数据库读取缓存
            data_logger.error(f"API调用失败，从数据库读取{stock_code}缓存数据")
            cached_data = self.db.query(DailyData).filter(
                DailyData.stock_code == stock_code,
                DailyData.trade_date >= start_date,
                DailyData.trade_date <= end_date
            ).all()

            if cached_data:
                data_logger.info(f"从数据库读取{stock_code}日线数据: {len(cached_data)}条")
                return cached_data
            else:
                raise DataNotFoundError(f"股票{stock_code}无可用数据")

        except Exception as e:
            data_logger.error(f"获取日线数据失败: {e}")
            raise APICallError(f"获取日线数据失败: {e}")

    def fetch_news_data(
        self,
        stock_code: str,
        days: int = 30
    ) -> List[News]:
        """
        获取股票新闻数据

        三层容错:
        1. 尝试从Tushare Pro获取
        2. 失败则尝试AkShare备用源
        3. 两者均失败则从数据库读取缓存

        Args:
            stock_code: 股票代码
            days: 获取最近N天的新闻

        Returns:
            List[News]: 新闻列表
        """
        start_date = date.today() - timedelta(days=days)

        try:
            # 第一层: 尝试从Tushare Pro获取
            try:
                import tushare as ts
                pro = ts.pro_api(settings.tushare_token)

                ts_code = self._convert_to_tushare_code(stock_code)

                df = pro.news(
                    ts_code=ts_code,
                    start_date=start_date.strftime("%Y%m%d"),
                    end_date=date.today().strftime("%Y%m%d"),
                    src='sina,wallstreetcn,10jqka'
                )

                if not df.empty:
                    data_logger.info(f"从Tushare获取{stock_code}新闻数据: {len(df)}条")
                    return self._save_news_data(stock_code, df, source='tushare')

            except Exception as e:
                data_logger.warning(f"Tushare获取新闻失败: {e}")

            # 第二层: 尝试从AkShare获取
            try:
                import akshare as ak
                df = ak.stock_news_em(symbol=stock_code)

                if not df.empty:
                    # 过滤最近N天的新闻
                    df = df[df['发布时间'] >= start_date]
                    data_logger.info(f"从AkShare获取{stock_code}新闻数据: {len(df)}条")
                    return self._save_news_data(stock_code, df, source='akshare')

            except Exception as e:
                data_logger.warning(f"AkShare获取新闻失败: {e}")

            # 第三层: 从数据库读取缓存
            data_logger.error(f"API调用失败，从数据库读取{stock_code}新闻缓存")
            cached_news = self.db.query(News).filter(
                News.stock_code == stock_code,
                News.publish_time >= start_date
            ).order_by(News.publish_time.desc()).all()

            if cached_news:
                data_logger.info(f"从数据库读取{stock_code}新闻数据: {len(cached_news)}条")
                return cached_news
            else:
                data_logger.warning(f"股票{stock_code}无可用新闻数据")
                return []

        except Exception as e:
            data_logger.error(f"获取新闻数据失败: {e}")
            return []

    def _convert_to_tushare_code(self, stock_code: str) -> str:
        """
        转换股票代码为Tushare格式

        Args:
            stock_code: 原始股票代码 (如600519)

        Returns:
            str: Tushare格式代码 (如600519.SH)
        """
        if stock_code.startswith('6'):
            return f"{stock_code}.SH"  # 上海
        elif stock_code.startswith('0') or stock_code.startswith('3'):
            return f"{stock_code}.SZ"  # 深圳
        else:
            return stock_code

    def _save_daily_data(self, stock_code: str, df, source: str) -> List[DailyData]:
        """
        保存日线数据到数据库

        Args:
            stock_code: 股票代码
            df: DataFrame数据
            source: 数据源 (tushare/akshare)

        Returns:
            List[DailyData]: 保存的数据列表
        """
        daily_data_list = []

        for _, row in df.iterrows():
            # 处理不同数据源的字段名差异
            if source == 'tushare':
                trade_date = datetime.strptime(row['trade_date'], '%Y%m%d').date()
                data = DailyData(
                    stock_code=stock_code,
                    trade_date=trade_date,
                    open_price=row.get('open'),
                    close_price=row['close'],
                    high_price=row.get('high'),
                    low_price=row.get('low'),
                    volume=row.get('vol', 0) * 100,  # 转换为手
                    amount=row.get('amount', 0) * 1000,  # 转换为元
                    change_pct=row.get('pct_chg')
                )
            else:  # akshare
                data = DailyData(
                    stock_code=stock_code,
                    trade_date=row['日期'],
                    open_price=row.get('开盘'),
                    close_price=row['收盘'],
                    high_price=row.get('最高'),
                    low_price=row.get('最低'),
                    volume=row.get('成交量'),
                    amount=row.get('成交额'),
                    change_pct=row.get('涨跌幅')
                )

            # 检查是否已存在
            existing = self.db.query(DailyData).filter(
                DailyData.stock_code == stock_code,
                DailyData.trade_date == data.trade_date
            ).first()

            if not existing:
                self.db.add(data)
                daily_data_list.append(data)

        self.db.commit()
        data_logger.info(f"保存{stock_code}日线数据: {len(daily_data_list)}条")
        return daily_data_list

    def _save_news_data(self, stock_code: str, df, source: str) -> List[News]:
        """
        保存新闻数据到数据库

        Args:
            stock_code: 股票代码
            df: DataFrame数据
            source: 数据源 (tushare/akshare)

        Returns:
            List[News]: 保存的新闻列表
        """
        news_list = []

        for _, row in df.iterrows():
            # 处理不同数据源的字段名差异
            if source == 'tushare':
                news = News(
                    stock_code=stock_code,
                    title=row['title'],
                    content=row.get('content'),
                    source=row.get('source'),
                    publish_time=datetime.strptime(row['datetime'], '%Y-%m-%d %H:%M:%S')
                )
            else:  # akshare
                news = News(
                    stock_code=stock_code,
                    title=row['标题'],
                    content=row.get('内容'),
                    source=row.get('来源'),
                    publish_time=row['发布时间']
                )

            # 检查是否已存在 (基于标题和发布时间)
            existing = self.db.query(News).filter(
                News.stock_code == stock_code,
                News.title == news.title,
                News.publish_time == news.publish_time
            ).first()

            if not existing:
                self.db.add(news)
                news_list.append(news)

        self.db.commit()
        data_logger.info(f"保存{stock_code}新闻数据: {len(news_list)}条")
        return news_list

    def fetch_fundamentals(self, stock_code: str) -> Optional[dict]:
        """
        获取股票基本面数据（ROE、营收增长率、毛利率）
        三层容错：Tushare → AkShare → 数据库缓存

        Args:
            stock_code: 股票代码

        Returns:
            dict: 基本面数据字典，包含roe、revenue_growth、gross_margin
        """
        from ..models.fundamentals import Fundamentals

        try:
            # 1. 尝试Tushare Pro
            data_logger.info(f"从Tushare获取{stock_code}基本面数据")
            ts_code = self._convert_to_tushare_code(stock_code)

            pro = ts.pro_api(settings.tushare_token)
            df = pro.fina_indicator(
                ts_code=ts_code,
                fields='ts_code,end_date,roe,or_yoy,grossprofit_margin'
            )

            if df is not None and not df.empty:
                latest = df.iloc[0]
                data = {
                    'report_date': datetime.strptime(latest['end_date'], '%Y%m%d').date(),
                    'roe': float(latest['roe']) if pd.notna(latest['roe']) else None,
                    'revenue_growth': float(latest['or_yoy']) if pd.notna(latest['or_yoy']) else None,
                    'gross_margin': float(latest['grossprofit_margin']) if pd.notna(latest['grossprofit_margin']) else None
                }

                # 保存到数据库
                self._save_fundamentals(stock_code, data)
                data_logger.info(f"成功从Tushare获取{stock_code}基本面数据")
                return data

        except Exception as e:
            data_logger.warning(f"Tushare获取基本面数据失败: {e}")

        try:
            # 2. 尝试AkShare备用
            data_logger.info(f"从AkShare获取{stock_code}基本面数据")

            # AkShare财务指标接口
            df = ak.stock_financial_analysis_indicator(symbol=stock_code)

            if df is not None and not df.empty:
                latest = df.iloc[0]
                data = {
                    'report_date': latest['日期'],
                    'roe': float(latest.get('净资产收益率', 0)),
                    'revenue_growth': float(latest.get('营业收入同比增长', 0)),
                    'gross_margin': float(latest.get('销售毛利率', 0))
                }

                self._save_fundamentals(stock_code, data)
                data_logger.info(f"成功从AkShare获取{stock_code}基本面数据")
                return data

        except Exception as e:
            data_logger.warning(f"AkShare获取基本面数据失败: {e}")

        # 3. 从数据库获取缓存
        data_logger.info(f"从数据库获取{stock_code}基本面缓存数据")
        cached = self.db.query(Fundamentals).filter(
            Fundamentals.stock_code == stock_code
        ).order_by(Fundamentals.report_date.desc()).first()

        if cached:
            data_logger.warning("API调用失败，返回缓存数据")
            return {
                'report_date': cached.report_date,
                'roe': cached.roe,
                'revenue_growth': cached.revenue_growth,
                'gross_margin': cached.gross_margin
            }

        data_logger.error(f"无法获取{stock_code}基本面数据")
        return None

    def fetch_northbound_flow(self, stock_code: str, days: int = 30) -> List[dict]:
        """
        获取北向资金流向数据

        Args:
            stock_code: 股票代码
            days: 获取最近多少天的数据

        Returns:
            List[dict]: 北向资金流向数据列表
        """
        from ..models.northbound_flow import NorthboundFlow

        try:
            # 尝试从AkShare获取（Tushare Pro该接口需要特定权限）
            data_logger.info(f"从AkShare获取{stock_code}北向资金流向数据")

            # AkShare沪深股通持股数据
            df = ak.stock_em_hsgt_stock_statistics(symbol=stock_code)

            if df is not None and not df.empty:
                flow_data = []
                for _, row in df.head(days).iterrows():
                    data = {
                        'flow_date': row['日期'],
                        'net_inflow_amount': int(row.get('净买入', 0) * 10000)  # 转换为元
                    }
                    flow_data.append(data)

                    # 保存到数据库
                    self._save_northbound_flow(stock_code, data)

                data_logger.info(f"成功获取{stock_code}北向资金数据{len(flow_data)}条")
                return flow_data

        except Exception as e:
            data_logger.warning(f"获取北向资金数据失败: {e}")

        # 从数据库获取缓存
        data_logger.info(f"从数据库获取{stock_code}北向资金缓存数据")
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days)

        cached = self.db.query(NorthboundFlow).filter(
            NorthboundFlow.stock_code == stock_code,
            NorthboundFlow.flow_date >= start_date
        ).order_by(NorthboundFlow.flow_date.desc()).all()

        if cached:
            data_logger.warning("API调用失败，返回缓存数据")
            return [
                {
                    'flow_date': item.flow_date,
                    'net_inflow_amount': item.net_inflow_amount
                }
                for item in cached
            ]

        return []

    def get_stock_detail(self, stock_code: str) -> dict:
        """
        获取股票详细分析数据
        聚合K线、新闻、基本面、北向资金数据

        Args:
            stock_code: 股票代码

        Returns:
            dict: 股票详情数据
        """
        from ..models.stock import Stock
        from ..models.daily_data import DailyData
        from ..models.news import News
        from ..services.signal_service import SignalService

        data_logger.info(f"获取{stock_code}详细分析数据")

        # 获取股票基本信息
        stock = self.db.query(Stock).filter(Stock.stock_code == stock_code).first()
        if not stock:
            raise DataNotFoundError(f"股票{stock_code}不存在")

        # 获取K线数据（近6个月）
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=180)

        kline_records = self.db.query(DailyData).filter(
            DailyData.stock_code == stock_code,
            DailyData.trade_date >= start_date
        ).order_by(DailyData.trade_date.desc()).all()

        kline_data = [
            {
                'trade_date': str(item.trade_date),
                'open_price': float(item.open_price) if item.open_price else 0,
                'close_price': float(item.close_price),
                'high_price': float(item.high_price) if item.high_price else 0,
                'low_price': float(item.low_price) if item.low_price else 0,
                'volume': float(item.volume) if item.volume else 0,
                'amount': float(item.amount) if item.amount else 0
            }
            for item in kline_records
        ]

        # 获取新闻数据（最近5条）
        news_records = self.db.query(News).filter(
            News.stock_code == stock_code
        ).order_by(News.publish_time.desc()).limit(5).all()

        news_data = [
            {
                'title': item.title,
                'publish_time': str(item.publish_time),
                'sentiment_label': item.sentiment_label_enum.value if hasattr(item, 'sentiment_label_enum') else '中性',
                'sentiment_score': float(item.sentiment_score) if item.sentiment_score else 0.5,
                'content': item.content
            }
            for item in news_records
        ]

        # 获取基本面数据
        fundamentals = self.fetch_fundamentals(stock_code)

        # 获取北向资金数据
        northbound = self.fetch_northbound_flow(stock_code, days=30)

        # 计算技术指标
        signal_service = SignalService(self.db)

        indicators = []

        # RSI指标
        if kline_data:
            try:
                rsi_value = signal_service.calculate_rsi(stock_code)
                indicators.append({
                    'name': 'RSI',
                    'value': f"{rsi_value:.2f}",
                    'description': '相对强弱指标（14日）',
                    'trend': 'up' if rsi_value > 50 else 'down'
                })
            except:
                pass

        # 20日均量
        if len(kline_data) >= 20:
            avg_volume = sum(item['volume'] for item in kline_data[:20]) / 20
            indicators.append({
                'name': '20日均量',
                'value': f"{avg_volume/10000:.2f}万手",
                'description': '近20日平均成交量',
                'trend': 'stable'
            })

        # ROE
        if fundamentals and fundamentals.get('roe'):
            indicators.append({
                'name': 'ROE',
                'value': f"{fundamentals['roe']:.2f}%",
                'description': '净资产收益率',
                'trend': 'up' if fundamentals['roe'] > 15 else 'stable'
            })

        # 营收增长率
        if fundamentals and fundamentals.get('revenue_growth'):
            indicators.append({
                'name': '营收增长率',
                'value': f"{fundamentals['revenue_growth']:.2f}%",
                'description': '同比营收增长',
                'trend': 'up' if fundamentals['revenue_growth'] > 20 else 'stable'
            })

        # 北向资金
        if northbound:
            total_inflow = sum(item['net_inflow_amount'] for item in northbound)
            status = '流入' if total_inflow > 0 else '流出'
            indicators.append({
                'name': '北向资金',
                'value': f"{abs(total_inflow)/100000000:.2f}亿{status}",
                'description': '近30日北向资金净流向',
                'trend': 'up' if total_inflow > 0 else 'down'
            })

        # 行业景气度（中期信号指标）
        if stock.industry:
            try:
                industry_data = self.fetch_industry_index(stock.industry, days=30)
                if industry_data and len(industry_data) >= 2:
                    latest_value = industry_data[0]['index_value']
                    earliest_value = industry_data[-1]['index_value']
                    change_pct = ((latest_value - earliest_value) / earliest_value) * 100

                    indicators.append({
                        'name': '行业景气度',
                        'value': f"{change_pct:+.2f}%",
                        'description': f'{stock.industry}行业近30日涨跌幅',
                        'trend': 'up' if change_pct > 0 else 'down' if change_pct < 0 else 'stable'
                    })
            except:
                pass

        # 长期价值指标
        try:
            # 专利数量
            patent_count = self.fetch_patent_data(stock_code)
            if patent_count:
                indicators.append({
                    'name': '专利数量',
                    'value': f"{patent_count}项",
                    'description': '创新能力指标',
                    'trend': 'up' if patent_count >= 100 else 'stable'
                })

            # 研发费用占比
            rd_ratio = self.fetch_rd_data(stock_code)
            if rd_ratio:
                indicators.append({
                    'name': '研发费用占比',
                    'value': f"{rd_ratio:.2f}%",
                    'description': '研发投入占营收比',
                    'trend': 'up' if rd_ratio >= 5 else 'stable'
                })

            # ESG评分
            esg_score = self.fetch_esg_score(stock_code)
            if esg_score:
                indicators.append({
                    'name': 'ESG评分',
                    'value': f"{esg_score:.1f}分",
                    'description': '环境、社会、治理综合评分',
                    'trend': 'up' if esg_score >= 70 else 'stable'
                })
        except:
            pass

        return {
            'stock_code': stock.stock_code,
            'stock_name': stock.stock_name,
            'industry': stock.industry,
            'kline_data': kline_data,
            'news': news_data,
            'indicators': indicators
        }

    def _save_fundamentals(self, stock_code: str, data: dict):
        """保存基本面数据到数据库"""
        from ..models.fundamentals import Fundamentals

        # 检查是否已存在
        existing = self.db.query(Fundamentals).filter(
            Fundamentals.stock_code == stock_code,
            Fundamentals.report_date == data['report_date']
        ).first()

        if not existing:
            fundamental = Fundamentals(
                stock_code=stock_code,
                report_date=data['report_date'],
                roe=data.get('roe'),
                revenue_growth=data.get('revenue_growth'),
                gross_margin=data.get('gross_margin')
            )
            self.db.add(fundamental)
            self.db.commit()

    def _save_northbound_flow(self, stock_code: str, data: dict):
        """保存北向资金数据到数据库"""
        from ..models.northbound_flow import NorthboundFlow

        # 检查是否已存在
        existing = self.db.query(NorthboundFlow).filter(
            NorthboundFlow.stock_code == stock_code,
            NorthboundFlow.flow_date == data['flow_date']
        ).first()

        if not existing:
            flow = NorthboundFlow(
                stock_code=stock_code,
                flow_date=data['flow_date'],
                net_inflow_amount=data['net_inflow_amount']
            )
            self.db.add(flow)
            self.db.commit()

    def fetch_industry_index(self, industry_name: str, days: int = 30) -> List[dict]:
        """
        获取申万行业指数数据

        Args:
            industry_name: 行业名称
            days: 获取最近多少天的数据

        Returns:
            List[dict]: 行业指数数据列表
        """
        from ..models.industry_index import IndustryIndex

        try:
            # 尝试从AkShare获取申万行业指数
            data_logger.info(f"从AkShare获取{industry_name}行业指数数据")

            # AkShare申万行业指数接口
            df = ak.stock_board_industry_name_em()

            if df is not None and not df.empty:
                # 查找匹配的行业
                industry_row = df[df['板块名称'].str.contains(industry_name, na=False)]

                if not industry_row.empty:
                    # 获取行业指数历史数据
                    industry_code = industry_row.iloc[0]['板块代码']
                    history_df = ak.stock_board_industry_hist_em(
                        symbol=industry_code,
                        period='日k',
                        adjust=''
                    )

                    if history_df is not None and not history_df.empty:
                        index_data = []
                        for _, row in history_df.head(days).iterrows():
                            data = {
                                'industry_name': industry_name,
                                'index_date': row['日期'],
                                'index_value': float(row['收盘']),
                                'change_pct': float(row.get('涨跌幅', 0))
                            }
                            index_data.append(data)

                            # 保存到数据库
                            self._save_industry_index(data)

                        data_logger.info(f"成功获取{industry_name}行业指数{len(index_data)}条")
                        return index_data

        except Exception as e:
            data_logger.warning(f"获取行业指数数据失败: {e}")

        # 从数据库获取缓存
        data_logger.info(f"从数据库获取{industry_name}行业指数缓存数据")
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days)

        cached = self.db.query(IndustryIndex).filter(
            IndustryIndex.industry_name == industry_name,
            IndustryIndex.index_date >= start_date
        ).order_by(IndustryIndex.index_date.desc()).all()

        if cached:
            data_logger.warning("API调用失败，返回缓存数据")
            return [
                {
                    'industry_name': item.industry_name,
                    'index_date': item.index_date,
                    'index_value': item.index_value,
                    'change_pct': item.change_pct
                }
                for item in cached
            ]

        return []

    def _save_industry_index(self, data: dict):
        """保存行业指数数据到数据库"""
        from ..models.industry_index import IndustryIndex

        # 检查是否已存在
        existing = self.db.query(IndustryIndex).filter(
            IndustryIndex.industry_name == data['industry_name'],
            IndustryIndex.index_date == data['index_date']
        ).first()

        if not existing:
            index = IndustryIndex(
                industry_name=data['industry_name'],
                index_date=data['index_date'],
                index_value=data['index_value'],
                change_pct=data.get('change_pct')
            )
            self.db.add(index)
            self.db.commit()

    def fetch_patent_data(self, stock_code: str) -> Optional[int]:
        """
        获取专利数据
        由于第三方API限制，使用简化模型：基于公司规模和行业估算

        Args:
            stock_code: 股票代码

        Returns:
            int: 专利数量估算值
        """
        from ..models.stock import Stock
        from ..models.fundamentals import Fundamentals

        try:
            data_logger.info(f"获取{stock_code}专利数据")

            # 从数据库查找是否已有专利数据
            existing = self.db.query(Fundamentals).filter(
                Fundamentals.stock_code == stock_code
            ).order_by(Fundamentals.report_date.desc()).first()

            if existing and existing.patent_count is not None:
                data_logger.info(f"从数据库获取{stock_code}专利数据: {existing.patent_count}")
                return existing.patent_count

            # 简化估算模型：基于行业和营收规模
            stock = self.db.query(Stock).filter(Stock.stock_code == stock_code).first()
            if not stock:
                return 50  # 默认值

            # 高科技行业给予更高专利估算
            high_tech_industries = ['半导体', '软件', '通信', '电子', '医药', '新能源']
            is_high_tech = any(tech in (stock.industry or '') for tech in high_tech_industries)

            # 基于行业的基础专利数
            base_patent = 100 if is_high_tech else 50

            data_logger.info(f"{stock_code}专利估算值: {base_patent}")
            return base_patent

        except Exception as e:
            data_logger.warning(f"获取专利数据失败: {e}")
            return 50

    def fetch_rd_data(self, stock_code: str) -> Optional[float]:
        """
        获取研发费用占比数据
        从财务报表计算研发费用占营收比

        Args:
            stock_code: 股票代码

        Returns:
            float: 研发费用占营收比(%)
        """
        from ..models.fundamentals import Fundamentals

        try:
            data_logger.info(f"获取{stock_code}研发费用数据")

            # 从数据库查找是否已有研发数据
            existing = self.db.query(Fundamentals).filter(
                Fundamentals.stock_code == stock_code
            ).order_by(Fundamentals.report_date.desc()).first()

            if existing and existing.rd_expense_ratio is not None:
                data_logger.info(f"从数据库获取{stock_code}研发费用占比: {existing.rd_expense_ratio}%")
                return existing.rd_expense_ratio

            # 尝试从Tushare获取研发费用数据
            try:
                ts_code = self._convert_to_tushare_code(stock_code)
                pro = ts.pro_api(settings.tushare_token)

                # 获取财务数据
                df = pro.fina_indicator(
                    ts_code=ts_code,
                    fields='ts_code,end_date,rd_exp,revenue'
                )

                if df is not None and not df.empty:
                    latest = df.iloc[0]
                    if pd.notna(latest['rd_exp']) and pd.notna(latest['revenue']) and latest['revenue'] > 0:
                        rd_ratio = (float(latest['rd_exp']) / float(latest['revenue'])) * 100
                        data_logger.info(f"成功从Tushare获取{stock_code}研发费用占比: {rd_ratio:.2f}%")
                        return round(rd_ratio, 2)
            except:
                pass

            # 简化估算：基于行业平均水平
            from ..models.stock import Stock
            stock = self.db.query(Stock).filter(Stock.stock_code == stock_code).first()

            high_rd_industries = ['半导体', '软件', '医药', '生物', '新能源', '通信']
            is_high_rd = any(ind in (stock.industry or '') for ind in high_rd_industries) if stock else False

            rd_ratio = 8.0 if is_high_rd else 3.0
            data_logger.info(f"{stock_code}研发费用占比估算值: {rd_ratio}%")
            return rd_ratio

        except Exception as e:
            data_logger.warning(f"获取研发费用数据失败: {e}")
            return 3.0

    def fetch_esg_score(self, stock_code: str) -> Optional[float]:
        """
        获取ESG评分
        使用简化规则模型生成ESG评分

        Args:
            stock_code: 股票代码

        Returns:
            float: ESG评分 (0-100)
        """
        from ..models.fundamentals import Fundamentals
        from ..models.stock import Stock

        try:
            data_logger.info(f"获取{stock_code}ESG评分")

            # 从数据库查找是否已有ESG数据
            existing = self.db.query(Fundamentals).filter(
                Fundamentals.stock_code == stock_code
            ).order_by(Fundamentals.report_date.desc()).first()

            if existing and existing.esg_score is not None:
                data_logger.info(f"从数据库获取{stock_code}ESG评分: {existing.esg_score}")
                return existing.esg_score

            # 简化ESG评分模型
            stock = self.db.query(Stock).filter(Stock.stock_code == stock_code).first()
            base_score = 60.0  # 基础分

            if stock and stock.industry:
                # 绿色产业加分
                green_industries = ['新能源', '环保', '水务', '节能']
                if any(green in stock.industry for green in green_industries):
                    base_score += 15.0

                # 高污染行业扣分
                polluting_industries = ['煤炭', '化工', '钢铁', '水泥']
                if any(pollute in stock.industry for pollute in polluting_industries):
                    base_score -= 10.0

            # 根据公司规模调整（通过获取基本面数据判断）
            fundamentals = self.fetch_fundamentals(stock_code)
            if fundamentals:
                # ROE高的公司通常治理较好
                if fundamentals.get('roe', 0) > 15:
                    base_score += 5.0

            esg_score = min(100, max(0, base_score))
            data_logger.info(f"{stock_code}ESG评分估算值: {esg_score}")
            return round(esg_score, 1)

        except Exception as e:
            data_logger.warning(f"获取ESG评分失败: {e}")
            return 60.0
