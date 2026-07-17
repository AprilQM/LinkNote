from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import Optional
import time, math

from app.database import get_db
from app.cores.auth import get_current_user
from app.models.users import User
from app.repositories.analytics_repo import AnalyticsRepo
from app.cores.log import LoggedRoute
from pydantic import BaseModel


class DurationUpdate(BaseModel):
    visitor_id: str = ""
    duration: int = 0
    path: str = ""

router = APIRouter(prefix="/api/analytics", tags=["analytics"], route_class=LoggedRoute)


def _get_period_range(period: str) -> tuple:
    """根据period获取时间范围 (start_ts, end_ts)"""
    now = int(time.time())
    today_start = int(time.mktime(time.strptime(time.strftime("%Y-%m-%d"), "%Y-%m-%d")))

    if period == "today":
        return today_start, now
    elif period == "yesterday":
        return today_start - 86400, today_start
    elif period == "this_week":
        weekday = time.localtime().tm_wday
        week_start = today_start - weekday * 86400
        return week_start, now
    elif period == "last_week":
        weekday = time.localtime().tm_wday
        week_start = today_start - weekday * 86400
        return week_start - 604800, week_start
    elif period == "this_month":
        month_start = int(time.mktime(time.strptime(time.strftime("%Y-%m-01"), "%Y-%m-%d")))
        return month_start, now
    elif period == "last_month":
        month_start = int(time.mktime(time.strptime(time.strftime("%Y-%m-01"), "%Y-%m-%d")))
        last_month_start = month_start - 86400 * time.localtime(month_start - 1).tm_mday
        return last_month_start, month_start
    else:
        return today_start, now


@router.api_route("/track", methods=["GET", "POST"])
def track_visit(path: str = "", ip: str = "", user_agent: str = "",
                    visitor_id: str = "", referer: str = "", user_id: int = 0,
                    db: Session = Depends(get_db)):
    """记录页面访问"""
    AnalyticsRepo.create_visit_log(
        db, path=path, ip=ip or "unknown",
        user_agent=user_agent or None,
        visitor_id=visitor_id or None,
        referer=referer or None,
        user_id=user_id if user_id > 0 else None
    )
    return {"message": "success"}


@router.post("/update-duration", tags=["analytics"])
def update_duration(data: DurationUpdate, db: Session = Depends(get_db)):
    """更新最近一条访问记录的停留时长"""
    last_log = AnalyticsRepo.get_last_visit(db, data.visitor_id, data.path)
    if last_log:
        last_log.duration = data.duration
        db.commit()
        return {"message": "success", "data": {"success": True}}
    return {"message": "success", "data": {"success": False}}


@router.get("/summary")
def get_summary(period: str = "today",
                db: Session = Depends(get_db),
                current_user: User = Depends(get_current_user)):
    """获取汇总数据"""
    if not (current_user.is_admin or current_user.id == 1):
        raise HTTPException(status_code=403, detail="无权限")

    start_ts, end_ts = _get_period_range(period)

    pv = AnalyticsRepo.get_visit_count(db, start_ts, end_ts)
    uv = AnalyticsRepo.get_unique_visitors(db, start_ts, end_ts)
    ip_count = AnalyticsRepo.get_unique_ips(db, start_ts, end_ts)
    avg_duration = AnalyticsRepo.get_avg_duration(db, start_ts, end_ts)
    bounce_count = AnalyticsRepo.get_bounce_count(db, start_ts, end_ts)
    new_visitor = AnalyticsRepo.get_new_visitor_count(db, start_ts, end_ts)

    return {
        "message": "success",
        "data": {
            "pv": pv, "uv": uv, "ip_count": ip_count,
            "avg_duration": avg_duration,
            "bounce_rate": round(bounce_count / pv * 100, 1) if pv > 0 else 0,
            "new_visitor_rate": round(new_visitor / uv * 100, 1) if uv > 0 else 0,
        }
    }


@router.get("/trends")
def get_trends(period: str = "today",
               granularity: str = "hour",
               compare: str = "",
               db: Session = Depends(get_db),
               current_user: User = Depends(get_current_user)):
    """获取趋势数据"""
    if not (current_user.is_admin or current_user.id == 1):
        raise HTTPException(status_code=403, detail="无权限")

    start_ts, end_ts = _get_period_range(period)
    data = AnalyticsRepo.get_trend_data(db, start_ts, end_ts, granularity)

    compare_data = []
    if compare:
        c_start, c_end = _get_period_range(compare)
        compare_data = AnalyticsRepo.get_trend_data(db, c_start, c_end, granularity)

    return {
        "message": "success",
        "data": {
            "current": data,
            "compare": compare_data
        }
    }


@router.get("/users")
def get_user_ranking(period: str = "today", limit: int = 10,
                     db: Session = Depends(get_db),
                     current_user: User = Depends(get_current_user)):
    if not (current_user.is_admin or current_user.id == 1):
        raise HTTPException(status_code=403, detail="无权限")
    start_ts, end_ts = _get_period_range(period)
    data = AnalyticsRepo.get_user_ranking(db, start_ts, end_ts, limit)
    from app.repositories import user_repo
    enriched = []
    for item in data:
        u = user_repo.get_user_by_id(db, item["user_id"])
        enriched.append({"user_id": item["user_id"], "username": u.username if u else "未知", "count": item["count"]})
    return {"message": "success", "data": enriched}

@router.get("/pages")
def get_page_ranking(period: str = "today", limit: int = 10,
                     db: Session = Depends(get_db),
                     current_user: User = Depends(get_current_user)):
    """页面访问排名"""
    if not (current_user.is_admin or current_user.id == 1):
        raise HTTPException(status_code=403, detail="无权限")

    start_ts, end_ts = _get_period_range(period)
    data = AnalyticsRepo.get_page_ranking(db, start_ts, end_ts, limit)

    return {"message": "success", "data": data}


@router.get("/ips")
def get_ip_ranking(period: str = "today", limit: int = 10,
                   db: Session = Depends(get_db),
                   current_user: User = Depends(get_current_user)):
    """IP访问排名"""
    if not (current_user.is_admin or current_user.id == 1):
        raise HTTPException(status_code=403, detail="无权限")

    start_ts, end_ts = _get_period_range(period)
    data = AnalyticsRepo.get_ip_ranking(db, start_ts, end_ts, limit)

    return {"message": "success", "data": data}


@router.get("/logs")
def get_logs(page: int = 1, limit: int = 20,
             db: Session = Depends(get_db),
             current_user: User = Depends(get_current_user)):
    """访问日志"""
    if not (current_user.is_admin or current_user.id == 1):
        raise HTTPException(status_code=403, detail="无权限")

    skip = (page - 1) * limit
    data = AnalyticsRepo.get_logs(db, skip, limit)
    total = AnalyticsRepo.get_log_count(db)

    return {
        "message": "success",
        "data": {
            "logs": data,
            "total": total,
            "page": page,
            "limit": limit
        }
    }


@router.get("/online")
def get_online_count(db: Session = Depends(get_db),
                     current_user: User = Depends(get_current_user)):
    """实时在线人数（从Socket.IO获取）"""
    if not (current_user.is_admin or current_user.id == 1):
        raise HTTPException(status_code=403, detail="无权限")

    count = 0
    try:
        from app.cores.socketio_server import sio
        import asyncio
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                fut = asyncio.run_coroutine_threadsafe(
                    _count_sio_rooms(sio), loop
                )
                count = fut.result(timeout=3)
            else:
                count = len(sio.rooms)
        except:
            count = len(sio.rooms)
    except:
        count = 0

    return {"message": "success", "data": {"online": count}}


async def _count_sio_rooms(sio):
    """统计Socket.IO在线用户数"""
    try:
        return len(sio.rooms)
    except:
        return 0

