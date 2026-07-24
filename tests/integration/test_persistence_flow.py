from pathlib import Path

from ai_3d_talker.bootstrap import build_agent
from ai_3d_talker.infrastructure.config import AppSettings


def test_default_agent_restores_conversation_from_sqlite(tmp_path: Path) -> None:
    settings = AppSettings.model_validate(
        {"llm_provider": "mock", "data_dir": tmp_path, "environment": "test"}
    )
    first_agent = build_agent(settings)
    first_reply = first_agent.chat("需要跨重启保存")
    first_agent.close()

    second_agent = build_agent(settings)
    restored = second_agent.get_conversation(first_reply.conversation_id)
    second_agent.close()

    assert len(restored.messages) == 2
    assert restored.messages[0].content == "需要跨重启保存"
