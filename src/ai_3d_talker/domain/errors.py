"""Project error hierarchy with stable user-facing codes."""

from __future__ import annotations


class AI3DTalkerError(Exception):
    """Base class for expected project errors."""

    code = "AI3D_ERROR"
    default_user_message = "操作失败，请稍后重试。"

    def __init__(self, message: str, *, user_message: str | None = None) -> None:
        super().__init__(message)
        self.user_message = user_message or self.default_user_message


class ConfigurationError(AI3DTalkerError):
    code = "AI3D_CONFIG"
    default_user_message = "应用配置不完整，请检查设置。"


class AuthenticationError(AI3DTalkerError):
    code = "AI3D_AUTH"
    default_user_message = "模型服务认证失败，请检查 API Key。"


class RateLimitError(AI3DTalkerError):
    code = "AI3D_RATE_LIMIT"
    default_user_message = "模型服务请求过于频繁，请稍后重试。"


class NetworkError(AI3DTalkerError):
    code = "AI3D_NETWORK"
    default_user_message = "无法连接模型服务，请检查网络后重试。"


class ProviderError(AI3DTalkerError):
    code = "AI3D_PROVIDER"
    default_user_message = "模型服务暂时不可用，请稍后重试。"


class CapabilityNotSupportedError(ProviderError):
    code = "AI3D_CAPABILITY"
    default_user_message = "当前模型不支持该功能。"


class RequestCancelledError(AI3DTalkerError):
    code = "AI3D_CANCELLED"
    default_user_message = "请求已取消。"


class ConversationNotFoundError(AI3DTalkerError):
    code = "AI3D_CONVERSATION_NOT_FOUND"
    default_user_message = "没有找到该对话，可能已被删除。"


class PersistenceError(AI3DTalkerError):
    code = "AI3D_PERSISTENCE"
    default_user_message = "本地数据读写失败，请检查磁盘空间或数据目录。"
