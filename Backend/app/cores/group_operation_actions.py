from app.cores.group_operations import group_operation
from app.repositories import user_repo, tag_repo
from app.cores.notification_service import notification_service


@group_operation("add_experience")
def batch_add_experience(db, group_id, user_ids, amount=0, **kwargs):
    """批量加经验"""
    for user_id in user_ids:
        try:
            user = user_repo.get_user_by_id(db, user_id)
            if user:
                user.experience = max(0, (user.experience or 0) + amount)
                db.commit()
        except Exception as e:
            print("NOTIF_ERROR:", e)
    return True


@group_operation("add_tag")
def batch_add_tag(db, group_id, user_ids, tag_id=0, **kwargs):
    """批量上标签"""
    success_count = 0
    for user_id in user_ids:
        try:
            if tag_repo.add_user_to_tag(db, tag_id, user_id):
                success_count += 1
        except Exception as e:
            print("NOTIF_ERROR:", e)
    return True


@group_operation("send_notification")
def batch_send_notification(db, group_id, user_ids, content="", **kwargs):
    """批量发通知"""
    success_count = 0
    for user_id in user_ids:
        try:
            notification_service.create_notification(
                db, user_id,
                title="系统通知",
                content=content,
                priority=1
            )
            success_count += 1
        except Exception as e:
            print("NOTIF_ERROR:", e)
    return True


@group_operation("remove_tag")
def batch_remove_tag(db, group_id, user_ids, tag_id=0, **kwargs):
    """批量移除标签"""
    success_count = 0
    for user_id in user_ids:
        try:
            if tag_repo.remove_user_from_tag(db, tag_id, user_id):
                success_count += 1
        except Exception as e:
            print("NOTIF_ERROR:", e)
    return True

