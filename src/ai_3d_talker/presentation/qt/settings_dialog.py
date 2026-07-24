"""Desktop model configuration dialog."""

from __future__ import annotations

from PySide6.QtCore import Slot
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ai_3d_talker.domain.errors import ConfigurationError
from ai_3d_talker.infrastructure.config import (
    AppSettings,
    EditableSettings,
    UserSettingsStore,
)


class SettingsDialog(QDialog):
    """Save non-secret settings locally and API keys in the OS credential store."""

    def __init__(
        self,
        settings: AppSettings,
        store: UserSettingsStore,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._store = store
        self._has_existing_key = settings.deepseek_api_key is not None
        self.setWindowTitle("模型设置")
        self.setModal(True)
        self.setMinimumWidth(480)

        root = QVBoxLayout(self)
        description = QLabel(
            "API Key 将保存到 Windows 凭据库，不会写入项目或 settings.json。", self
        )
        description.setWordWrap(True)
        root.addWidget(description)

        form = QFormLayout()
        self.provider_combo = QComboBox(self)
        self.provider_combo.addItem("离线 Mock（无需网络）", "mock")
        self.provider_combo.addItem("DeepSeek API", "deepseek")
        provider_index = self.provider_combo.findData(settings.llm_provider.lower())
        self.provider_combo.setCurrentIndex(max(provider_index, 0))

        self.model_input = QLineEdit(settings.deepseek_model or "", self)
        self.model_input.setPlaceholderText("请按 DeepSeek 官方文档填写当前模型名")
        self.base_url_input = QLineEdit(settings.deepseek_base_url, self)
        self.api_key_input = QLineEdit(self)
        self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.api_key_input.setPlaceholderText(
            "已安全保存，留空保持不变" if self._has_existing_key else "输入 DeepSeek API Key"
        )
        self.timeout_input = QDoubleSpinBox(self)
        self.timeout_input.setRange(5, 600)
        self.timeout_input.setValue(settings.deepseek_timeout_seconds)
        self.timeout_input.setSuffix(" 秒")
        self.retry_input = QSpinBox(self)
        self.retry_input.setRange(0, 10)
        self.retry_input.setValue(settings.deepseek_max_retries)

        form.addRow("模型服务", self.provider_combo)
        form.addRow("DeepSeek 模型", self.model_input)
        form.addRow("API 地址", self.base_url_input)
        form.addRow("API Key", self.api_key_input)
        form.addRow("超时时间", self.timeout_input)
        form.addRow("最大重试", self.retry_input)
        root.addLayout(form)

        precedence_note = QLabel(
            "系统环境变量和项目 .env 的优先级高于此处设置。设置保存后需重启应用。",
            self,
        )
        precedence_note.setWordWrap(True)
        root.addWidget(precedence_note)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel,
            parent=self,
        )
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        root.addWidget(buttons)

    @Slot()
    def _save(self) -> None:
        provider = str(self.provider_combo.currentData())
        model = self.model_input.text().strip()
        base_url = self.base_url_input.text().strip()
        new_api_key = self.api_key_input.text().strip()

        if provider == "deepseek" and not model:
            QMessageBox.warning(self, "缺少模型名称", "使用 DeepSeek 时必须填写模型名称。")
            return
        if provider == "deepseek" and not (new_api_key or self._has_existing_key):
            QMessageBox.warning(self, "缺少 API Key", "使用 DeepSeek 时必须填写 API Key。")
            return
        if not base_url.startswith("https://"):
            QMessageBox.warning(self, "API 地址无效", "API 地址必须使用 HTTPS。")
            return

        editable = EditableSettings(
            llm_provider=provider,
            deepseek_base_url=base_url,
            deepseek_model=model,
            deepseek_timeout_seconds=self.timeout_input.value(),
            deepseek_max_retries=self.retry_input.value(),
        )
        try:
            self._store.save(editable, api_key=new_api_key or None)
        except ConfigurationError as error:
            QMessageBox.critical(self, f"保存失败 · {error.code}", error.user_message)
            return
        self.accept()
