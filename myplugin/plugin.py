# -*- coding: utf-8 -*-
"""
Main plugin class.

Rename ``MyPlugin`` to match your plugin and update the imports accordingly.
"""

import os
import subprocess
import sys

from qgis.PyQt.QtCore import Qt, QCoreApplication
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAction, QMenu, QMessageBox

from kadas.kadasgui import KadasPluginInterface

from .core.utils import plugin_path
from .logger import get_logger

LOG = get_logger()

# Plugin metadata shown in the About dialog – update before releasing
_PLUGIN_NAME = "My Plugin"
_PLUGIN_VERSION = "0.1.0"
_PLUGIN_AUTHOR = "Michael Lanini"
_PLUGIN_URL = "https://github.com/your-org/your-plugin"


class MyPlugin:
    """Main plugin class, instantiated by ``classFactory`` in ``__init__.py``.

    KADAS calls ``initGui()`` once the plugin is enabled, and ``unload()``
    when it is disabled or the application is closed.

    The plugin registers three ribbon actions:

    - **Main panel**     – toggles ``MainDockWidget`` (right-side panel with
      demo Qt widgets)
    - **Settings**       – toggles ``SettingsDockWidget``
    - **About**          – shows an informational ``QMessageBox``
    - **Open log**       – opens the log file in the system text viewer
    """

    def __init__(self, iface):
        # Cast the generic iface to the richer KadasPluginInterface.
        self.iface: KadasPluginInterface = KadasPluginInterface.cast(iface)

        # Dock widget instances (created lazily on first toggle)
        self._main_dock = None
        self._settings_dock = None

        # All ribbon actions – stored so they can be removed in unload()
        self._actions: list[QAction] = []

        # QMenu that groups all actions under the "Plugins" ribbon tab
        self._menu: QMenu | None = None

        LOG.info("%s plugin instantiated", _PLUGIN_NAME)

    # ------------------------------------------------------------------
    # Plugin lifecycle
    # ------------------------------------------------------------------

    def initGui(self) -> None:  # noqa: N802
        """Create and register ribbon buttons under the 'Plugins' ribbon tab."""
        icon = plugin_path("resources", "icon.svg")

        # ---- Main panel action (checkable toggle) -----
        self._panel_action = self._make_action(
            icon_path=icon,
            text=self.tr("My Plugin"),
            tooltip=self.tr("Open / close the main panel"),
            checkable=True,
            callback=self._toggle_main_dock,
        )

        # ---- Settings action (checkable toggle) -------
        self._settings_action = self._make_action(
            icon_path=icon,
            text=self.tr("Settings"),
            tooltip=self.tr("Open / close plugin settings"),
            checkable=True,
            callback=self._toggle_settings_dock,
        )

        # ---- About action (non-checkable) -------------
        self._about_action = self._make_action(
            icon_path=icon,
            text=self.tr("About…"),
            tooltip=self.tr("Plugin information"),
            checkable=False,
            callback=self.show_about,
        )

        # ---- Open log file action (non-checkable) -----
        self._log_action = self._make_action(
            icon_path=icon,
            text=self.tr("Open log file"),
            tooltip=self.tr("Open the plugin log file in the system viewer"),
            checkable=False,
            callback=self.open_log_file,
        )

        # ---- Group all actions in a QMenu and expose them under a
        #      dedicated "Plugins" ribbon tab (CUSTOM_TAB)  ---------------
        self._menu = QMenu(self.tr(_PLUGIN_NAME), self.iface.mainWindow())
        self._menu.setIcon(QIcon(icon))
        self._menu.addAction(self._panel_action)
        self._menu.addAction(self._settings_action)
        self._menu.addSeparator()
        self._menu.addAction(self._about_action)
        self._menu.addAction(self._log_action)

        self.iface.addActionMenu(
            self.tr(_PLUGIN_NAME),
            QIcon(icon),
            self._menu,
            self.iface.PLUGIN_MENU,
            self.iface.CUSTOM_TAB,
            self.tr("Plugins"),
        )

        LOG.debug("MyPlugin.initGui() – %d actions registered", len(self._actions))

    def unload(self) -> None:
        """Remove all UI elements and close open dock panels."""
        # Close docks gracefully
        for dock in (self._main_dock, self._settings_dock):
            if dock is not None:
                dock.close()

        # Remove the menu from the ribbon
        if self._menu is not None:
            self.iface.removeActionMenu(
                self._menu,
                self.iface.PLUGIN_MENU,
                self.iface.CUSTOM_TAB,
                self.tr("Plugins"),
            )
            self._menu = None
        self._actions.clear()
        LOG.info("MyPlugin unloaded")

    # ------------------------------------------------------------------
    # Dock toggling
    # ------------------------------------------------------------------

    def _toggle_main_dock(self, checked: bool) -> None:
        """Show or hide the main panel dock widget."""
        if self._main_dock is None:
            try:
                from .gui.main_dock import MainDockWidget  # lazy import

                self._main_dock = MainDockWidget(
                    iface=self.iface,
                    action=self._panel_action,
                    parent=self.iface.mainWindow(),
                )
                self._main_dock.setObjectName("MyPluginMainDock")
                self._main_dock.visibilityChanged.connect(
                    self._panel_action.setChecked
                )
                self.iface.mainWindow().addDockWidget(
                    Qt.RightDockWidgetArea, self._main_dock
                )
                LOG.info("MainDockWidget added to right dock area")
            except Exception as exc:
                QMessageBox.critical(
                    self.iface.mainWindow(),
                    "Error",
                    f"Failed to open the main panel:\n{exc}",
                )
                self._panel_action.setChecked(False)
                return

        if checked:
            self._main_dock.show()
            self._main_dock.raise_()
        else:
            self._main_dock.hide()

    def _toggle_settings_dock(self, checked: bool) -> None:
        """Show or hide the settings dock widget."""
        if self._settings_dock is None:
            try:
                from .gui.settings_dock import SettingsDockWidget  # lazy import

                self._settings_dock = SettingsDockWidget(
                    iface=self.iface,
                    action=self._settings_action,
                    parent=self.iface.mainWindow(),
                )
                self._settings_dock.setObjectName("MyPluginSettingsDock")
                self._settings_dock.visibilityChanged.connect(
                    self._settings_action.setChecked
                )
                self.iface.mainWindow().addDockWidget(
                    Qt.RightDockWidgetArea, self._settings_dock
                )
                LOG.info("SettingsDockWidget added to right dock area")
            except Exception as exc:
                QMessageBox.critical(
                    self.iface.mainWindow(),
                    "Error",
                    f"Failed to open settings:\n{exc}",
                )
                self._settings_action.setChecked(False)
                return

        if checked:
            self._settings_dock.show()
            self._settings_dock.raise_()
        else:
            self._settings_dock.hide()

    # ------------------------------------------------------------------
    # About dialog
    # ------------------------------------------------------------------

    def show_about(self) -> None:
        """Show the About ``QMessageBox``."""
        text = f"""
<h3>{_PLUGIN_NAME}</h3>
<p><b>Version {_PLUGIN_VERSION}</b></p>
<p>
  A KADAS Albireo 2 plugin template.<br>
  Adapt this template to build your own KADAS Python plugin.
</p>
<p>
  Author: {_PLUGIN_AUTHOR}<br>
  Repository: <a href="{_PLUGIN_URL}">{_PLUGIN_URL}</a>
</p>
<p style="font-size:10px; color:gray;">
  Built on top of KADAS Albireo 2 · GPL-2.0 licence
</p>
"""
        QMessageBox.about(
            self.iface.mainWindow(),
            f"About {_PLUGIN_NAME}",
            text,
        )
        LOG.debug("About dialog shown")

    # ------------------------------------------------------------------
    # Log file viewer
    # ------------------------------------------------------------------

    def open_log_file(self) -> None:
        """Open the plugin log file with the system's default text viewer."""
        log_path = os.environ.get(
            "MYPLUGIN_LOG", os.path.expanduser("~/.kadas/myplugin.log")
        )
        if not os.path.exists(log_path):
            QMessageBox.information(
                self.iface.mainWindow(),
                "Log file not found",
                f"No log file exists yet at:\n{log_path}\n\n"
                "The file is created on the first log entry.",
            )
            return
        try:
            if sys.platform.startswith("win"):
                os.startfile(log_path)  # type: ignore[attr-defined]
            elif sys.platform.startswith("darwin"):
                subprocess.Popen(["open", log_path])
            else:
                subprocess.Popen(["xdg-open", log_path])
        except Exception as exc:
            QMessageBox.warning(
                self.iface.mainWindow(),
                "Cannot open log",
                f"Failed to open the log file:\n{exc}",
            )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _make_action(
        self,
        icon_path: str,
        text: str,
        tooltip: str,
        checkable: bool,
        callback,
    ) -> QAction:
        """Create a :class:`QAction`, connect it and add it to ``_actions``."""
        action = QAction(QIcon(icon_path), text)
        action.setToolTip(tooltip)
        action.setCheckable(checkable)
        if checkable:
            action.toggled.connect(callback)
        else:
            action.triggered.connect(callback)
        self._actions.append(action)
        return action

    def tr(self, message: str) -> str:  # noqa: D401
        """Translate *message* using Qt's translation mechanism."""
        return QCoreApplication.translate("MyPlugin", message)
