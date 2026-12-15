# Push notifications :
from firebase_admin import messaging
from firebase_admin.exceptions import FirebaseError

# UUID :
import uuid

# Collections :
from collections import defaultdict

# Date Time :
from datetime import datetime, timezone

# Firebase :
from app.firebase import realtime_db
from app.exceptions import BadRequestError

# Constants :
from app.constants.notification import (
    HOUSE_NOTIFICATIONS,
    WORKER_NOTIFICATIONS,
    MAX_UNREAD_NOTIFICATIONS,
    MAX_READ_NOTIFICATIONS,
    SUPPORTED_NOTIFICATION_LANGUAGES,
)

def _get_notification_ref(
    user_id: str,
    recipient: str,
    category: str = None,
):
    if recipient not in ("households", "workers"):
        raise BadRequestError(
            code="INVALID_NOTIFICATION_RECIPIENT",
            message="The notification recipient is invalid",
        )

    if not user_id:
        raise BadRequestError(
            code="INVALID_NOTIFICATION_USER_ID",
            message="The notification user ID is invalid",
        )

    path = f"{recipient}/{user_id}/notifications"

    if category is not None:
        if category not in ("unread", "read"):
            raise BadRequestError(
                code="INVALID_NOTIFICATION_CATEGORY",
                message="The notification category is invalid",
            )

        path = f"{path}/{category}"

    return realtime_db.reference(path)

def _get_notification_timestamp(notification: dict) -> int:
    if not isinstance(notification, dict):
        return 0

    return notification.get("created_at", 0) or 0

def _get_notifications(
    user_id: str,
    recipient: str,
    category: str,
) -> dict:

    notifications = _get_notification_ref(
        user_id=user_id,
        recipient=recipient,
        category=category,
    ).get() or {}

    if not isinstance(notifications, dict):
        return {}

    return dict(
        sorted(
            notifications.items(),
            key=lambda item: (
                _get_notification_timestamp(item[1]),
                item[0],
            ),
            reverse=True,
        )
    )

def get_household_notification(event: str) -> dict:
    notification = HOUSE_NOTIFICATIONS.get(event)

    if notification is None:
        raise BadRequestError(
            code="UNKNOWN_HOUSEHOLD_NOTIFICATION_EVENT",
            message=f"Unknown household notification event: {event}",
        )

    return notification

def get_worker_notification(event: str) -> dict:
    notification = WORKER_NOTIFICATIONS.get(event)

    if notification is None:
        raise BadRequestError(
            code="UNKNOWN_WORKER_NOTIFICATION_EVENT",
            message=f"Unknown worker notification event: {event}",
        )

    return notification

def get_preferred_language(
    user_id: str,
    recipient: str,
) -> str:

    preferences = realtime_db.reference(
        f"{recipient}/{user_id}/preferences"
    ).get() or {}

    language = preferences.get("language", "en")

    if language not in SUPPORTED_NOTIFICATION_LANGUAGES:
        return "en"

    return language

def enforce_notification_limit(
    user_id: str,
    recipient: str,
    category: str,
):

    limits = {
        "unread": MAX_UNREAD_NOTIFICATIONS,
        "read": MAX_READ_NOTIFICATIONS,
    }

    if category not in limits:
        raise BadRequestError(
            code="INVALID_NOTIFICATION_CATEGORY",
            message="The notification category is invalid",
        )

    notifications_ref = _get_notification_ref(
        user_id=user_id,
        recipient=recipient,
        category=category,
    )

    notifications = notifications_ref.get() or {}

    if not isinstance(notifications, dict):
        return

    while len(notifications) >= limits[category]:

        oldest_id = min(
            notifications,
            key=lambda notification_id: _get_notification_timestamp(
                notifications[notification_id]
            ),
        )

        notifications_ref.child(oldest_id).delete()

        del notifications[oldest_id]

def send_push_notification(
    user_id: str,
    recipient: str,
    notification_id: str,
    notification: dict,
    metadata: dict = None,
) -> dict:

    if recipient not in ("households", "workers"):
        raise BadRequestError(
            code="INVALID_NOTIFICATION_RECIPIENT",
            message="The notification recipient is invalid",
        )

    metadata = metadata or {}

    devices_ref = realtime_db.reference(
        f"{recipient}/{user_id}/devices"
    )

    devices = devices_ref.get() or {}

    if not isinstance(devices, dict) or not devices:
        return {"sent": 0, "failed": 0}

    sent = 0
    failed = 0

    for device_id, device in devices.items():

        if not isinstance(device, dict):
            continue

        if not device.get("is_active", False):
            continue

        token = device.get("fcm_token")

        if not token:
            continue

        message = messaging.Message(
            notification=messaging.Notification(
                title=notification.get("title", ""),
                body=notification.get("description", ""),
            ),
            data={
                "notification_id": str(notification_id),
                "type": str(notification.get("type", "system")),
                "section": str(recipient),
                **{
                    str(key): str(value)
                    for key, value in metadata.items()
                },
            },
            token=token,
        )

        try:
            messaging.send(message)
            sent += 1

        except messaging.UnregisteredError:
            devices_ref.child(device_id).delete()
            failed += 1

        except FirebaseError as error:
            print(f"FCM error for device {device_id}: {error}")
            failed += 1

    return {
        "sent": sent,
        "failed": failed,
    }

def create_notification(
    user_id: str,
    recipient: str,
    notification: dict,
    metadata: dict = None,
) -> str:

    metadata = metadata or {}

    if not isinstance(metadata, dict):
        raise BadRequestError(
            code="INVALID_NOTIFICATION_METADATA",
            message="The notification metadata is invalid",
        )

    notification_ref = _get_notification_ref(
        user_id=user_id,
        recipient=recipient,
    )

    enforce_notification_limit(
        user_id=user_id,
        recipient=recipient,
        category="unread",
    )

    language_data = {}

    for language in SUPPORTED_NOTIFICATION_LANGUAGES:
        language_notification = notification[language]
        formatter = defaultdict(str, metadata)

        language_data[language] = {
            "title": language_notification["title"].format_map(formatter),
            "description": language_notification["description"].format_map(formatter),
        }

    notification_id = str(uuid.uuid4())

    notification_data = {
        "type": notification["type"],
        "created_at": int(
            datetime.now(timezone.utc).timestamp() * 1000
        ),
        "language": language_data,
        "metadata": metadata,
    }

    notification_ref.child(
        f"unread/{notification_id}"
    ).set(notification_data)


    preferred_language = get_preferred_language(
    user_id=user_id,
    recipient=recipient,
)

    push_content = language_data.get(
        preferred_language,
        language_data.get("en", {}),
    )
    send_push_notification(
        user_id=user_id,
        recipient=recipient,
        notification_id=notification_id,
        notification={
            "title": push_content.get("title", ""),
            "description": push_content.get("description", ""),
            "type": notification["type"],
        },
        metadata=metadata,
    )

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
    event: str,
    metadata: dict = None,
) -> dict:

    workers = realtime_db.reference("workers").get() or {}

    if not isinstance(workers, dict) or not workers:
        return {}

    notification = get_worker_notification(event)

    notification_ids = {}

    for worker_id, worker_data in workers.items():

        if not isinstance(worker_data, dict):
            continue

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

    return _get_notifications(
        user_id=user_id,
        recipient=recipient,
        category="unread",
    )

def get_read_notifications(
    user_id: str,
    recipient: str,
) -> dict:

    return _get_notifications(
        user_id=user_id,
        recipient=recipient,
        category="read",
    )

def mark_notification_as_read(
    user_id: str,
    recipient: str,
    notification_id: str,
) -> bool:

    if not notification_id:
        raise BadRequestError(
            code="INVALID_NOTIFICATION_ID",
            message="The notification ID is invalid",
        )

    notifications_ref = _get_notification_ref(
        user_id=user_id,
        recipient=recipient,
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

        oldest_id = min(
            read_notifications,
            key=lambda item: _get_notification_timestamp(
                read_notifications[item]
            ),
        )

        updates[f"read/{oldest_id}"] = None

        del read_notifications[oldest_id]

    updates[f"unread/{notification_id}"] = None
    updates[f"read/{notification_id}"] = notification

    notifications_ref.update(updates)

    return True
