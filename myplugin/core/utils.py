# -*- coding: utf-8 -*-
"""Utility helpers for myplugin."""

import os


def plugin_path(*parts: str) -> str:
    """Return an absolute path inside the plugin package directory.

    Example::

        plugin_path("resources", "icon.png")
        # → /path/to/myplugin/resources/icon.png

    :param parts: Path components relative to the plugin root.
    :returns: Absolute path string.
    """
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), *parts)


def tr(message: str) -> str:
    """Translate *message* via Qt's QCoreApplication mechanism.

    Useful outside of QObject subclasses where ``self.tr()`` is not available.

    :param message: Source string to translate.
    :returns: Translated string, or the original if no translation is found.
    """
    from qgis.PyQt.QtCore import QCoreApplication

    return QCoreApplication.translate("myplugin", message)
