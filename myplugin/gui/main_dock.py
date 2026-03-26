# -*- coding: utf-8 -*-
"""
Main dockable panel for myplugin.

Demonstrates the most commonly used Qt widgets inside a QDockWidget that is
anchored to the right side of the KADAS map viewer.

Widgets shown
-------------
Layout classes : QVBoxLayout, QHBoxLayout, QFormLayout
Interactive    : QLineEdit, QPushButton, QComboBox, QSpinBox, QCheckBox
Display        : QLabel, QGroupBox, QProgressBar, QTableWidget
"""

import os

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QFont
from qgis.PyQt.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDockWidget,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ..logger import get_logger

LOG = get_logger()


class MainDockWidget(QDockWidget):
    """Main dockable panel.

    Add the dock to the KADAS main window like this::

        self.iface.mainWindow().addDockWidget(Qt.RightDockWidgetArea, dock)

    :param iface: ``KadasPluginInterface`` instance.
    :param action: The ribbon toggle action (kept in sync with visibility).
    :param parent: Optional parent widget.
    """

    def __init__(self, iface, action=None, parent=None):
        super().__init__("My Plugin", parent)

        self.iface = iface
        self._action = action

        # Allow docking on either side
        self.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)
        self.setMinimumWidth(280)

        # Keep the ribbon button in sync when the user closes the dock
        self.visibilityChanged.connect(self._on_visibility_changed)

        self._setup_ui()
        LOG.info("MainDockWidget created")

    # ------------------------------------------------------------------
    # UI setup
    # ------------------------------------------------------------------

    def _setup_ui(self) -> None:
        """Build the full widget tree."""
        # Outer container + scroll area so the panel stays usable when narrow
        outer = QWidget()
        self.setWidget(outer)

        outer_layout = QVBoxLayout(outer)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        outer_layout.addWidget(scroll)

        # Inner container (inside the scroll area)
        inner = QWidget()
        scroll.setWidget(inner)

        layout = QVBoxLayout(inner)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        # ---- Title ---------------------------------------------------
        title_label = QLabel("My Plugin Panel")
        font = QFont()
        font.setPointSize(11)
        font.setBold(True)
        title_label.setFont(font)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)

        sub_label = QLabel(
            "Demonstration of common Qt widgets inside a QDockWidget."
        )
        sub_label.setWordWrap(True)
        sub_label.setStyleSheet("color: gray; font-size: 10px;")
        layout.addWidget(sub_label)

        # ---- Group: QFormLayout demo ---------------------------------
        layout.addWidget(self._build_form_group())

        # ---- Group: QHBoxLayout / buttons demo -----------------------
        layout.addWidget(self._build_buttons_group())

        # ---- Group: QComboBox / QSpinBox / QCheckBox demo ------------
        layout.addWidget(self._build_controls_group())

        # ---- Progress bar (initially hidden) -------------------------
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        # ---- Group: QTableWidget demo --------------------------------
        layout.addWidget(self._build_table_group())

        # ---- Status label --------------------------------------------
        self.status_label = QLabel("Ready.")
        self.status_label.setStyleSheet("color: gray; font-size: 10px;")
        layout.addWidget(self.status_label)

        layout.addStretch()

    # --- sub-group builders -------------------------------------------

    def _build_form_group(self) -> QGroupBox:
        """QFormLayout with QLabel + QLineEdit pairs."""
        group = QGroupBox("Form Layout (QFormLayout)")
        form = QFormLayout(group)
        form.setRowWrapPolicy(QFormLayout.WrapLongRows)

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Enter a name …")
        form.addRow(QLabel("Name:"), self.name_edit)

        self.email_edit = QLineEdit()
        self.email_edit.setPlaceholderText("user@example.com")
        form.addRow(QLabel("E-mail:"), self.email_edit)

        self.notes_edit = QLineEdit()
        self.notes_edit.setPlaceholderText("Optional notes …")
        form.addRow(QLabel("Notes:"), self.notes_edit)

        return group

    def _build_buttons_group(self) -> QGroupBox:
        """QHBoxLayout with multiple QPushButton."""
        group = QGroupBox("Button Row (QHBoxLayout + QPushButton)")
        h_layout = QHBoxLayout(group)

        self.run_btn = QPushButton("Run")
        self.run_btn.setToolTip("Simulate a long-running task")
        self.run_btn.clicked.connect(self._on_run_clicked)
        h_layout.addWidget(self.run_btn)

        self.clear_btn = QPushButton("Clear")
        self.clear_btn.setToolTip("Clear the table and form")
        self.clear_btn.clicked.connect(self._on_clear_clicked)
        h_layout.addWidget(self.clear_btn)

        self.populate_btn = QPushButton("Populate Table")
        self.populate_btn.setToolTip("Fill the table with sample rows")
        self.populate_btn.clicked.connect(self._on_populate_clicked)
        h_layout.addWidget(self.populate_btn)

        return group

    def _build_controls_group(self) -> QGroupBox:
        """Mixed controls: QComboBox, QSpinBox, QCheckBox."""
        group = QGroupBox("Mixed Controls")
        form = QFormLayout(group)

        # QComboBox
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Option A", "Option B", "Option C"])
        self.type_combo.currentTextChanged.connect(
            lambda t: self._set_status(f"Selected: {t}")
        )
        form.addRow(QLabel("Type (QComboBox):"), self.type_combo)

        # QSpinBox
        self.count_spin = QSpinBox()
        self.count_spin.setRange(1, 100)
        self.count_spin.setValue(5)
        self.count_spin.setSuffix(" items")
        form.addRow(QLabel("Count (QSpinBox):"), self.count_spin)

        # QCheckBox
        self.verbose_check = QCheckBox("Enable verbose mode")
        self.verbose_check.setChecked(False)
        self.verbose_check.stateChanged.connect(self._on_verbose_toggled)
        form.addRow(QLabel("Option (QCheckBox):"), self.verbose_check)

        return group

    def _build_table_group(self) -> QGroupBox:
        """QTableWidget with a few sample columns."""
        group = QGroupBox("Results Table (QTableWidget)")
        v = QVBoxLayout(group)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Value", "Status"])
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeToContents
        )
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setMinimumHeight(140)
        v.addWidget(self.table)

        return group

    # ------------------------------------------------------------------
    # Slots
    # ------------------------------------------------------------------

    def _on_run_clicked(self) -> None:
        """Simulate a task: show progress bar, fill the table."""
        name = self.name_edit.text().strip() or "Demo"
        count = self.count_spin.value()
        combo_val = self.type_combo.currentText()
        verbose = self.verbose_check.isChecked()

        LOG.info(
            "Run clicked — name=%s, count=%d, type=%s, verbose=%s",
            name, count, combo_val, verbose,
        )

        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)

        self.table.setRowCount(0)
        for i in range(1, count + 1):
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(i)))
            self.table.setItem(row, 1, QTableWidgetItem(f"{name}_{i}"))
            self.table.setItem(row, 2, QTableWidgetItem(f"{i * 1.5:.1f}"))
            self.table.setItem(
                row, 3, QTableWidgetItem("OK" if i % 3 != 0 else "WARN")
            )
            self.progress_bar.setValue(int(i / count * 100))

        self.progress_bar.setVisible(False)
        self._set_status(f"Generated {count} rows for '{name}'.")

    def _on_clear_clicked(self) -> None:
        """Clear form fields and table."""
        self.name_edit.clear()
        self.email_edit.clear()
        self.notes_edit.clear()
        self.table.setRowCount(0)
        self._set_status("Cleared.")
        LOG.debug("MainDockWidget: form and table cleared")

    def _on_populate_clicked(self) -> None:
        """Fill the table with a fixed set of demo rows."""
        demo_rows = [
            ("1", "Alpha",   "42.0",  "OK"),
            ("2", "Beta",    "13.7",  "WARN"),
            ("3", "Gamma",   "99.9",  "OK"),
            ("4", "Delta",   "0.0",   "ERROR"),
            ("5", "Epsilon", "55.5",  "OK"),
        ]
        self.table.setRowCount(0)
        for cols in demo_rows:
            row = self.table.rowCount()
            self.table.insertRow(row)
            for col, val in enumerate(cols):
                self.table.setItem(row, col, QTableWidgetItem(val))

        self._set_status("Table populated with demo data.")
        LOG.debug("Table populated with %d demo rows", len(demo_rows))

    def _on_verbose_toggled(self, state: int) -> None:
        enabled = state == Qt.Checked
        self._set_status(f"Verbose mode {'enabled' if enabled else 'disabled'}.")
        LOG.debug("Verbose toggled: %s", enabled)

    def _on_visibility_changed(self, visible: bool) -> None:
        """Keep the ribbon toggle action in sync with the dock's visibility."""
        if self._action is not None and self._action.isChecked() != visible:
            self._action.setChecked(visible)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _set_status(self, message: str) -> None:
        self.status_label.setText(message)
        LOG.info("Status: %s", message)

    def closeEvent(self, event) -> None:  # noqa: N802
        if self._action is not None and self._action.isChecked():
            self._action.setChecked(False)
        super().closeEvent(event)
