from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from app.models.analytics import VisitLog
from typing import Optional, List, Dict, Any
import time


class AnalyticsRepo:
    @staticmethod
    def create_visit_log(db: Session, path: str, ip: str, user_agent: Optional[str] = None,
                         visitor_id: Optional[str] = None, referer: Optional[str] = None, user_id: Optional[int] = None):
        log = VisitLog(
            path=path, ip=ip, user_agent=user_agent,
            visitor_id=visitor_id, referer=referer,
            user_id=user_id,
            created_at=int(time.time())
        )
        db.add(log)
        db.commit()
        db.refresh(log)
        return log

    @staticmethod
    def get_last_visit(db: Session, visitor_id: str, path: str = "") -> Optional[VisitLog]:
        q = db.query(VisitLog).filter(VisitLog.visitor_id == visitor_id)
        if path:
            q = q.filter(VisitLog.path == path)
        return q.order_by(VisitLog.created_at.desc()).first()

    @staticmethod
    def get_visit_count(db: Session, start_ts: int, end_ts: int) -> int:
        return db.query(func.count(VisitLog.id)).filter(
            VisitLog.created_at >= start_ts,
            VisitLog.created_at < end_ts
        ).scalar() or 0

    @staticmethod
    def get_unique_ips(db: Session, start_ts: int, end_ts: int) -> int:
        return db.query(func.count(func.distinct(VisitLog.ip))).filter(
            VisitLog.created_at >= start_ts,
            VisitLog.created_at < end_ts
        ).scalar() or 0

    @staticmethod
    def get_unique_visitors(db: Session, start_ts: int, end_ts: int) -> int:
        return db.query(func.count(func.distinct(VisitLog.visitor_id))).filter(
            VisitLog.created_at >= start_ts,
            VisitLog.created_at < end_ts
        ).scalar() or 0

    @staticmethod
    def get_new_visitor_count(db: Session, start_ts: int, end_ts: int) -> int:
        """新访客：在本时间段内首次出现的visitor_id"""
        from sqlalchemy import text
        sql = text("""
            SELECT COUNT(DISTINCT v.visitor_id)
            FROM visit_logs v
            LEFT JOIN (
                SELECT DISTINCT visitor_id FROM visit_logs
                WHERE created_at < :start_ts AND visitor_id IS NOT NULL AND visitor_id != ''
            ) old ON v.visitor_id = old.visitor_id
            WHERE v.created_at >= :start_ts AND v.created_at < :end_ts
            AND v.visitor_id IS NOT NULL AND v.visitor_id != ''
            AND old.visitor_id IS NULL
        """)
        result = db.execute(sql, {"start_ts": start_ts, "end_ts": end_ts})
        return result.scalar() or 0

    @staticmethod
    def get_avg_duration(db: Session, start_ts: int, end_ts: int) -> float:
        result = db.query(func.avg(VisitLog.duration)).filter(
            VisitLog.created_at >= start_ts,
            VisitLog.created_at < end_ts
        ).scalar()
        return round(result, 1) if result else 0.0

    @staticmethod
    def get_bounce_count(db: Session, start_ts: int, end_ts: int) -> int:
        """跳出：每次访问duration为0的记录数"""
        return db.query(func.count(VisitLog.id)).filter(
            VisitLog.created_at >= start_ts,
            VisitLog.created_at < end_ts,
            VisitLog.duration == 0
        ).scalar() or 0

    @staticmethod
    def get_trend_data(db: Session, start_ts: int, end_ts: int, granularity: str = "hour") -> list:
        """获取趋势数据"""
        if granularity == "hour":
            expr = func.floor((VisitLog.created_at - start_ts) / 3600).label("slot")
        elif granularity == "day":
            expr = func.floor((VisitLog.created_at - start_ts) / 86400).label("slot")
        elif granularity == "week":
            expr = func.floor((VisitLog.created_at - start_ts) / 604800).label("slot")
        else:
            expr = func.floor((VisitLog.created_at - start_ts) / 86400).label("slot")

        rows = db.query(
            expr,
            func.count(VisitLog.id).label("pv"),
            func.count(func.distinct(VisitLog.ip)).label("ip"),
            func.count(func.distinct(VisitLog.visitor_id)).label("uv")
        ).filter(
            VisitLog.created_at >= start_ts,
            VisitLog.created_at < end_ts
        ).group_by("slot").order_by("slot").all()

        return [{"slot": r[0], "pv": r[1], "ip": r[2], "uv": r[3]} for r in rows]

    @staticmethod
    def get_page_ranking(db: Session, start_ts: int, end_ts: int, limit: int = 10) -> list:
        rows = db.query(
            VisitLog.path,
            func.count(VisitLog.id).label("pv"),
            func.avg(VisitLog.duration).label("avg_duration")
        ).filter(
            VisitLog.created_at >= start_ts,
            VisitLog.created_at < end_ts
        ).group_by(VisitLog.path).order_by(func.count(VisitLog.id).desc()).limit(limit).all()

        return [{"path": r[0], "pv": r[1], "avg_duration": round(r[2], 1) if r[2] else 0} for r in rows]

    @staticmethod
    def get_ip_ranking(db: Session, start_ts: int, end_ts: int, limit: int = 10) -> list:
        rows = db.query(
            VisitLog.ip,
            func.count(VisitLog.id).label("count")
        ).filter(
            VisitLog.created_at >= start_ts,
            VisitLog.created_at < end_ts
        ).group_by(VisitLog.ip).order_by(func.count(VisitLog.id).desc()).limit(limit).all()

        return [{"ip": r[0], "count": r[1]} for r in rows]

    @staticmethod
    def get_user_ranking(db: Session, start_ts: int, end_ts: int, limit: int = 10) -> list:
        rows = db.query(
            VisitLog.user_id,
            func.count(VisitLog.id).label("count")
        ).filter(
            VisitLog.created_at >= start_ts,
            VisitLog.created_at < end_ts,
            VisitLog.user_id.isnot(None)
        ).group_by(VisitLog.user_id).order_by(func.count(VisitLog.id).desc()).limit(limit).all()
        return [{"user_id": r[0], "count": r[1]} for r in rows]

    @staticmethod
    def get_logs(db: Session, skip: int = 0, limit: int = 20) -> list:
        rows = db.query(VisitLog).order_by(VisitLog.created_at.desc()).offset(skip).limit(limit).all()
        return [{
            "id": r.id, "path": r.path, "ip": r.ip,
            "user_agent": r.user_agent, "visitor_id": r.visitor_id,
            "referer": r.referer, "duration": r.duration,
            "created_at": r.created_at
        } for r in rows]

    @staticmethod
    def get_log_count(db: Session) -> int:
        return db.query(func.count(VisitLog.id)).scalar() or 0
