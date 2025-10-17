from .auth import (
    get_current_user,
    get_current_active_user,
    get_news_owner,
    get_comment_owner,
    require_verified_author,
    require_admin
)

__all__ = [
    "get_current_user",
    "get_current_active_user",
    "get_news_owner",
    "get_comment_owner",
    "require_verified_author",
    "require_admin"
]
