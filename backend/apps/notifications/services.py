from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from .models import Notification


def create_notification(
    user,
    title: str,
    message: str,
    notification_type: str = "general",
    related_id: str = "",
):
    """Persist notification in DB and push over Channels WebSocket group if available."""
    notif = Notification.objects.create(
        user=user,
        title=title,
        message=message,
        notification_type=notification_type,
        related_id=related_id,
    )
    try:
        channel_layer = get_channel_layer()
        if channel_layer is not None:
            async_to_sync(channel_layer.group_send)(
                f"user_{user.id}",
                {
                    "type": "send_notification",
                    "payload": {
                        "id": str(notif.id),
                        "title": notif.title,
                        "message": notif.message,
                        "notification_type": notif.notification_type,
                        "related_id": notif.related_id,
                        "is_read": notif.is_read,
                        "created_at": notif.created_at.isoformat(),
                    },
                },
            )
    except Exception:
        # WebSocket dispatch is best-effort; DB persistence is authoritative
        pass
    return notif
