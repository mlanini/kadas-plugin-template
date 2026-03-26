# -*- coding: utf-8 -*-
"""
Settings dock panel for myplugin.

Provides a tabbed QDockWidget for editing and persisting plugin settings via
``QgsSettings``.  The panel groups settings into three tabs:

- **General** – basic user-facing options
- **Display** – visual / map-canvas behaviour
- **Advanced** – timeouts, debug flags, log path

Usage (from the main plugin class)::

    self._settings_dock = SettingsDockWidget(self.iface, self.iface.mainWindow())
    self.iface.mainWindow().addDockWidget(Qt.RightDockWidgetArea, self._settings_dock)
"""

import os
import subprocess
import sys

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QFont
from qgis.PyQt.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDockWidget,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

try:
    from qgis.core import QgsSettings
except ImportError:  # outside KADAS / test environment
    from qgis.PyQt.QtCore import QSettings as QgsSettings  # type: ignore

from ..logger import get_logger

LOG = get_logger()

# ------------------------------------------------------------------
# Settings key prefix – change "myplugin" to match your plugin name
# ------------------------------------------------------------------
_PREFIX = "myplugin/"


class SettingsDockWidget(QDockWidget):
    """Tabbed settings dock for myplugin.

    :param iface: ``KadasPluginInterface`` instance.
    :param action: Optional ribbon toggle action (kept in sync).
    :param parent: Optional parent widget.
    """

    def __init__(self, iface, action=None, parent=None):
        super().__init__("Settings – My Plugin", parent)

        self.iface = iface
        self._action = action
        self._settings = QgsSettings()

        self.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)
        self.setMinimumWidth(300)
        self.visibilityChanged.connect(self._on_visibility_changed)

        self._setup_ui()
        self._load_settings()
        LOG.info("SettingsDockWidget created")

    # ------------------------------------------------------------------
    # UI setup
    # ------------------------------------------------------------------

    def _setup_ui(self) -> None:
        outer = QWidget()
        self.setWidget(outer)

        outer_layout = QVBoxLayout(outer)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        outer_layout.addWidget(scroll)

        inner = QWidget()
        scroll.setWidget(inner)

        layout = QVBoxLayout(inner)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        # Header
        title = QLabel("Plugin Settings")
        f = QFont()
        f.setPointSize(11)
        f.setBold(True)
        title.setFont(f)
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Tab widget
        tabs = QTabWidget()
        tabs.addTab(self._build_general_tab(), "General")
        tabs.addTab(self._build_display_tab(), "Display")
        tabs.addTab(self._build_advanced_tab(), "Advanced")
        layout.addWidget(tabs)

        # Save / Reset buttons
        btn_row = QHBoxLayout()
        self.save_btn = QPushButton("Save")
        self.save_btn.clicked.connect(self._save_settings)
        btn_row.addWidget(self.save_btn)

        self.reset_btn = QPushButton("Reset defaults")
        self.reset_btn.clicked.connect(self._reset_defaults)
        btn_row.addWidget(self.reset_btn)
        layout.addLayout(btn_row)

        # Status line
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: gray; font-size: 10px;")
        layout.addWidget(self.status_label)

        layout.addStretch()

    # ---- Tab builders ------------------------------------------------

    def _build_general_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # ---- User group ----
        user_group = QGroupBox("User")
        user_form = QFormLayout(user_group)

        self.username_edit = QLineEdit()
        self.username_edit.setPlaceholderText("Your name")
        user_form.addRow("Username:", self.username_edit)

        self.language_combo = QComboBox()
        self.language_combo.addItems(["English", "Deutsch", "Français", "Italiano"])
        user_form.addRow("Language:", self.language_combo)

        layout.addWidget(user_group)

        # ---- Behaviour group ----
        behaviour_group = QGroupBox("Behaviour")
        behaviour_form = QFormLayout(behaviour_group)

        self.auto_open_check = QCheckBox("Open panel on KADAS startup")
        self.auto_open_check.setChecked(False)
        behaviour_form.addRow("", self.auto_open_check)

        self.confirm_delete_check = QCheckBox("Confirm before deleting layers")
        self.confirm_delete_check.setChecked(True)
        behaviour_form.addRow("", self.confirm_delete_check)

        layout.addWidget(behaviour_group)
        layout.addStretch()
        return widget

    def _build_display_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # ---- Map behaviour ----
        map_group = QGroupBox("Map")
        map_form = QFormLayout(map_group)

        self.auto_zoom_check = QCheckBox("Auto-zoom to results")
        self.auto_zoom_check.setChecked(True)
        map_form.addRow("", self.auto_zoom_check)

        self.group_layers_check = QCheckBox("Group layers by operation")
        self.group_layers_check.setChecked(True)
        map_form.addRow("", self.group_layers_check)

        self.opacity_spin = QSpinBox()
        self.opacity_spin.setRange(0, 100)
        self.opacity_spin.setValue(70)
        self.opacity_spin.setSuffix(" %")
        map_form.addRow("Layer opacity:", self.opacity_spin)

        layout.addWidget(map_group)

        # ---- Table ----
        table_group = QGroupBox("Table")
        table_form = QFormLayout(table_group)

        self.page_size_spin = QSpinBox()
        self.page_size_spin.setRange(5, 500)
        self.page_size_spin.setValue(50)
        self.page_size_spin.setSuffix(" rows")
        table_form.addRow("Page size:", self.page_size_spin)

        self.alt_rows_check = QCheckBox("Alternating row colours")
        self.alt_rows_check.setChecked(True)
        table_form.addRow("", self.alt_rows_check)

        layout.addWidget(table_group)
        layout.addStretch()
        return widget

    def _build_advanced_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # ---- Network ----
        net_group = QGroupBox("Network")
        net_form = QFormLayout(net_group)

        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(5, 600)
        self.timeout_spin.setValue(30)
        self.timeout_spin.setSuffix(" s")
        net_form.addRow("Request timeout:", self.timeout_spin)

        self.retry_spin = QSpinBox()
        self.retry_spin.setRange(0, 10)
        self.retry_spin.setValue(3)
        net_form.addRow("Max retries:", self.retry_spin)

        layout.addWidget(net_group)

        # ---- Logging ----
        log_group = QGroupBox("Logging")
        log_form = QFormLayout(log_group)

        self.log_level_combo = QComboBox()
        self.log_level_combo.addItems(["STANDARD", "DEBUG", "ERRORS"])
        log_form.addRow("Log level:", self.log_level_combo)

        self.debug_check = QCheckBox("Enable debug mode")
        self.debug_check.setChecked(False)
        log_form.addRow("", self.debug_check)

        # Log path + open button
        log_path_row = QHBoxLayout()
        self.log_path_edit = QLineEdit()
        self.log_path_edit.setReadOnly(True)
        self.log_path_edit.setText(
            os.environ.get("MYPLUGIN_LOG", os.path.expanduser("~/.kadas/myplugin.log"))
        )
        self.log_path_edit.setToolTip("Set MYPLUGIN_LOG env var to override")
        log_path_row.addWidget(self.log_path_edit)

        open_log_btn = QPushButton("Open")
        open_log_btn.setFixedWidth(55)
        open_log_btn.clicked.connect(self._open_log_file)
        log_path_row.addWidget(open_log_btn)
        log_form.addRow("Log file:", log_path_row)

        layout.addWidget(log_group)
        layout.addStretch()
        return widget

    # ------------------------------------------------------------------
    # Persistence helpers
    # ------------------------------------------------------------------

    def _load_settings(self) -> None:
        """Populate all widgets from QgsSettings."""
        s = self._settings
        try:
            self.username_edit.setText(s.value(f"{_PREFIX}username", "", type=str))
            self.language_combo.setCurrentText(
                s.value(f"{_PREFIX}language", "English", type=str)
            )
            self.auto_open_check.setChecked(
                s.value(f"{_PREFIX}auto_open", False, type=bool)
            )
            self.confirm_delete_check.setChecked(
                s.value(f"{_PREFIX}confirm_delete", True, type=bool)
            )
            self.auto_zoom_check.setChecked(
                s.value(f"{_PREFIX}auto_zoom", True, type=bool)
            )
            self.group_layers_check.setChecked(
                s.value(f"{_PREFIX}group_layers", True, type=bool)
            )
            self.opacity_spin.setValue(
                s.value(f"{_PREFIX}opacity", 70, type=int)
            )
            self.page_size_spin.setValue(
                s.value(f"{_PREFIX}page_size", 50, type=int)
            )
            self.alt_rows_check.setChecked(
                s.value(f"{_PREFIX}alt_rows", True, type=bool)
            )
            self.timeout_spin.setValue(
                s.value(f"{_PREFIX}timeout", 30, type=int)
            )
            self.retry_spin.setValue(
                s.value(f"{_PREFIX}retries", 3, type=int)
            )
            self.log_level_combo.setCurrentText(
                s.value(f"{_PREFIX}log_level", "STANDARD", type=str)
            )
            self.debug_check.setChecked(
                s.value(f"{_PREFIX}debug", False, type=bool)
            )
            self._set_status("Settings loaded.", "gray")
            LOG.debug("Settings loaded from QgsSettings (prefix=%s)", _PREFIX)
        except Exception as exc:
            self._set_status(f"Error loading settings: {exc}", "red")
            LOG.error("Failed to load settings: %s", exc, exc_info=True)

    def _save_settings(self) -> None:
        """Write all widget values to QgsSettings."""
        s = self._settings
        try:
            s.setValue(f"{_PREFIX}username",       self.username_edit.text())
            s.setValue(f"{_PREFIX}language",       self.language_combo.currentText())
            s.setValue(f"{_PREFIX}auto_open",      self.auto_open_check.isChecked())
            s.setValue(f"{_PREFIX}confirm_delete", self.confirm_delete_check.isChecked())
            s.setValue(f"{_PREFIX}auto_zoom",      self.auto_zoom_check.isChecked())
            s.setValue(f"{_PREFIX}group_layers",   self.group_layers_check.isChecked())
            s.setValue(f"{_PREFIX}opacity",        self.opacity_spin.value())
            s.setValue(f"{_PREFIX}page_size",      self.page_size_spin.value())
            s.setValue(f"{_PREFIX}alt_rows",       self.alt_rows_check.isChecked())
            s.setValue(f"{_PREFIX}timeout",        self.timeout_spin.value())
            s.setValue(f"{_PREFIX}retries",        self.retry_spin.value())
            s.setValue(f"{_PREFIX}log_level",      self.log_level_combo.currentText())
            s.setValue(f"{_PREFIX}debug",          self.debug_check.isChecked())
            s.sync()
            self._set_status("Settings saved.", "green")
            LOG.info("Settings saved to QgsSettings (prefix=%s)", _PREFIX)
            QMessageBox.information(
                self, "Settings saved", "Settings have been saved successfully."
            )
        except Exception as exc:
            self._set_status(f"Error saving: {exc}", "red")
            LOG.error("Failed to save settings: %s", exc, exc_info=True)

    def _reset_defaults(self) -> None:
        """Reset all widgets to their default values (does NOT save)."""
        self.username_edit.clear()
        self.language_combo.setCurrentText("English")
        self.auto_open_check.setChecked(False)
        self.confirm_delete_check.setChecked(True)
        self.auto_zoom_check.setChecked(True)
        self.group_layers_check.setChecked(True)
        self.opacity_spin.setValue(70)
        self.page_size_spin.setValue(50)
        self.alt_rows_check.setChecked(True)
        self.timeout_spin.setValue(30)
        self.retry_spin.setValue(3)
        self.log_level_combo.setCurrentText("STANDARD")
        self.debug_check.setChecked(False)
        self._set_status("Defaults restored (not yet saved).", "blue")
        LOG.debug("Settings reset to defaults in UI (not saved)")

    # ------------------------------------------------------------------
    # Misc helpers
    # ------------------------------------------------------------------

    def _open_log_file(self) -> None:
        """Open the log file with the system's default text viewer."""
        path = self.log_path_edit.text()
        if not os.path.exists(path):
            QMessageBox.warning(
                self, "Log file not found",
                f"The log file does not exist yet:\n{path}\n\n"
                "It will be created once the plugin logs its first message."
            )
            return
        try:
            if sys.platform.startswith("win"):
                os.startfile(path)  # type: ignore[attr-defined]
            elif sys.platform.startswith("darwin"):
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
        except Exception as exc:
            QMessageBox.warning(
                self, "Cannot open log",
                f"Failed to open the log file:\n{exc}"
            )

    def _set_status(self, message: str, colour: str = "gray") -> None:
        self.status_label.setText(message)
        self.status_label.setStyleSheet(
            f"color: {colour}; font-size: 10px;"
        )

    def _on_visibility_changed(self, visible: bool) -> None:
        if self._action is not None and self._action.isChecked() != visible:
            self._action.setChecked(visible)

    def closeEvent(self, event) -> None:  # noqa: N802
        if self._action is not None and self._action.isChecked():
            self._action.setChecked(False)
        super().closeEvent(event)
