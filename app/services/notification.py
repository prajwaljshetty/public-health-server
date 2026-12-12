
import uuid

from collections import defaultdict
from datetime import datetime, timezone

from app.firebase import realtime_db

from app.constants.notification import (
    HOUSE_NOTIFICATIONS,
    WORKER_NOTIFICATIONS,
    MAX_UNREAD_NOTIFICATIONS,
    MAX_READ_NOTIFICATIONS,
    SUPPORTED_NOTIFICATION_LANGUAGES
)

def get_household_notification(event: str) -> dict:
    notification = HOUSE_NOTIFICATIONS.get(event)

    if notification is None:
        raise ValueError(
            f"Unknown household notification event: {event}"
        )

    return notification

def get_worker_notification(event: str) -> dict:
    notification = WORKER_NOTIFICATIONS.get(event)

    if notification is None:
        raise ValueError(
            f"Unknown worker notification event: {event}"
        )

    return notification

def enforce_notification_limit(
    user_id: str,
    recipient: str,
    category: str,
):
    limits = {
        "unread": MAX_UNREAD_NOTIFICATIONS,
        "read": MAX_READ_NOTIFICATIONS,
    }

    if recipient not in ("households", "workers"):
        raise ValueError("Invalid notification recipient")

    if category not in limits:
        raise ValueError("Invalid notification category")

    notifications_ref = realtime_db.reference(
        f"{recipient}/{user_id}/notifications/{category}"
    )

    notifications = notifications_ref.get() or {}

    if not isinstance(notifications, dict):
        return

    while len(notifications) >= limits[category]:

        oldest_id = min(
            notifications,
            key=lambda notification_id: (
                notifications[notification_id] or {}
            ).get("created_at", 0)
        )

        notifications_ref.child(oldest_id).delete()

        del notifications[oldest_id]

def create_notification(
    user_id: str,
    recipient: str,
    notification: dict,
    metadata: dict = None,
) -> str:

    metadata = metadata or {}

    if recipient not in ("households", "workers"):
        raise ValueError("Invalid notification recipient")

    if not user_id:
        raise ValueError("Invalid user ID")

    enforce_notification_limit(
        user_id=user_id,
        recipient=recipient,
        category="unread",
    )

    notification_id = str(uuid.uuid4())

    language_data = {}

    for language in SUPPORTED_NOTIFICATION_LANGUAGES:
        language_data[language] = {
            "title": notification[language]["title"].format_map(
                defaultdict(str, metadata)
            ),
            "description": notification[language]["description"].format_map(
                defaultdict(str, metadata)
            ),
        }

    notification_data = {
        "type": notification["type"],
        "created_at": int(
            datetime.now(timezone.utc).timestamp() * 1000
        ),
        "language": language_data,
        "metadata": metadata,
    }

    realtime_db.reference(
        f"{recipient}/{user_id}/notifications/unread/{notification_id}"
    ).set(notification_data)

    return notification_id

def create_household_notification(
    user_id: str,
    event: str,
    metadata: dict = None,
) -> str:

    notification = get_household_notification(event)

    return create_notification(
        user_id=user_id,
        recipient="households",
        notification=notification,
        metadata=metadata,
    )

def create_worker_notification(
    user_id: str,
    event: str,
    metadata: dict = None,
) -> str:

    notification = get_worker_notification(event)

    return create_notification(
        user_id=user_id,
        recipient="workers",
        notification=notification,
        metadata=metadata,
    )

def create_workers_notifications(
    worker_ids: list[str],
    event: str,
    metadata: dict = None,
) -> dict:

    if not worker_ids:
        return {}

    notification = get_worker_notification(event)
    metadata = metadata or {}

    timestamp = int(datetime.now(timezone.utc).timestamp() * 1000)

    language_data = {}

    for language in SUPPORTED_NOTIFICATION_LANGUAGES:
        language_data[language] = {
            "title": notification[language]["title"].format_map(
                defaultdict(str, metadata)
            ),
            "description": notification[language]["description"].format_map(
                defaultdict(str, metadata)
            ),
        }

    notification_ids = {}

    for worker_id in set(worker_ids):
        notification_ids[worker_id] = create_notification(
            user_id=worker_id,
            recipient="workers",
            notification=notification,
            metadata=metadata,
        )

    return notification_ids

def get_unread_notifications(
    user_id: str,
    recipient: str,
) -> dict:

    if recipient not in ("households", "workers"):
        raise ValueError("Invalid notification recipient")

    notifications = realtime_db.reference(
        f"{recipient}/{user_id}/notifications/unread"
    ).get() or {}

    if not isinstance(notifications, dict):
        return {}

    return dict(
        sorted(
            notifications.items(),
            key=lambda item: (
                (item[1] or {}).get("created_at", 0),
                item[0],
            ),
            reverse=True,
        )
    )

def get_read_notifications(
    user_id: str,
    recipient: str,
) -> dict:

    if recipient not in ("households", "workers"):
        raise ValueError("Invalid notification recipient")

    if not user_id:
        raise ValueError("Invalid user ID")

    notifications = realtime_db.reference(
        f"{recipient}/{user_id}/notifications/read"
    ).get() or {}

    if not isinstance(notifications, dict):
        return {}

    return dict(
        sorted(
            notifications.items(),
            key=lambda item: (
                (item[1] or {}).get("created_at", 0),
                item[0],
            ),
            reverse=True,
        )
    )

def mark_notification_as_read(
    user_id: str,
    recipient: str,
    notification_id: str,
) -> bool:

    if recipient not in ("households", "workers"):
        raise ValueError("Invalid notification recipient")

    if not user_id or not notification_id:
        raise ValueError("Invalid user ID or notification ID")

    notifications_ref = realtime_db.reference(
        f"{recipient}/{user_id}/notifications"
    )

    unread_ref = notifications_ref.child(
        f"unread/{notification_id}"
    )

    notification = unread_ref.get()

    if notification is None:
        return False

    read_ref = notifications_ref.child("read")

    read_notifications = read_ref.get() or {}

    if not isinstance(read_notifications, dict):
        read_notifications = {}

    updates = {}

    while len(read_notifications) >= MAX_READ_NOTIFICATIONS:

        if not read_notifications:
            break

        oldest_id = min(
            read_notifications,
            key=lambda item: (
                (read_notifications[item] or {}).get("created_at", 0)
            )
        )

        updates[f"read/{oldest_id}"] = None
        del read_notifications[oldest_id]

    updates[f"unread/{notification_id}"] = None
    updates[f"read/{notification_id}"] = notification

    notifications_ref.update(updates)

    return True
