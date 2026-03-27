# KADAS Plugin Template

A minimal template for creating Python plugins for [KADAS Albireo 2](https://github.com/kadas-albireo/kadas-albireo2).

## Getting Started

### 1. Clone the template

```bash
git clone https://github.com/mlanini/kadas-plugin-template.git my-plugin
cd my-plugin
```

### 2. Rename the plugin

Replace every occurrence of `myplugin` / `MyPlugin` / `My Plugin` with your own plugin name:

| Placeholder | Description | Example |
|---|---|---|
| `myplugin` | Python package name (folder) | `myroutingtool` |
| `MyPlugin` | Class name | `MyRoutingTool` |
| `My Plugin` | Human-readable name | `My Routing Tool` |

At minimum, rename:
- The `myplugin/` folder
- `myplugin/metadata.txt` → update `name`, `description`, `author`, `email`, `repository`
- `myplugin/__init__.py` → update the import of `MyPlugin`
- `myplugin/plugin.py` → rename class `MyPlugin`

### 3. Install into KADAS

Copy (or symlink) the plugin folder into your KADAS user plugins directory:

**Windows:**
```
C:\Users\<username>\AppData\Roaming\Kadas\Kadas\profiles\default\python\plugins\
```

Using `mklink` (recommended for development):
```cmd
mklink /D "C:\Users\<username>\AppData\Roaming\Kadas\Kadas\profiles\default\python\plugins\myplugin" "C:\path\to\my-plugin\myplugin"
```

### 4. Enable the plugin

Start KADAS, open **Settings → Plugin Manager**, and activate your plugin.

---

## Project Structure

```
kadas-plugin-template/
├── myplugin/                   # Plugin package (rename this folder)
│   ├── __init__.py             # Plugin entry point (classFactory)
│   ├── metadata.txt            # QGIS/KADAS plugin metadata
│   ├── plugin.py               # Main plugin class (initGui / unload)
│   ├── resources/
│   │   ├── __init__.py
│   │   └── icon.png            # Toolbar icon (replace with your own)
│   ├── gui/
│   │   ├── __init__.py
│   │   ├── sample_dialog.py    # Example dialog
│   │   └── sample_dialog.ui    # Qt Designer UI file
│   ├── core/
│   │   ├── __init__.py
│   │   └── utils.py            # Utility functions
│   └── i18n/                   # Translation files (.ts / .qm)
├── .github/
│   └── workflows/
│       └── ci.yml              # GitHub Actions CI (flake8 + tests)
├── .gitignore
├── Makefile                    # Helpers: compile resources, translations, zip
├── LICENSE.txt
└── README.md
```

---

## Development

### Requirements

- KADAS Albireo 2 installed
- Python 3.x (bundled with KADAS)
- `pb_tool` or manual steps for packaging

### Compile Qt resources

```bash
make compile
```

### Build a ZIP for distribution

```bash
make zip
```

### Run linting

```bash
make lint
```

---

## Key KADAS APIs

| Import | Usage |
|---|---|
| `from kadas.kadasgui import KadasPluginInterface` | Main interface — cast from `iface` |
| `self.iface.addAction(action, self.iface.PLUGIN_MENU, self.iface.ANALYSIS_TAB)` | Add a ribbon button |
| `self.iface.removeAction(...)` | Remove a ribbon button on unload |
| `self.iface.mapCanvas()` | Access the main map canvas |
| `self.iface.getRibbonWidget()` | Access the ribbon widget |

Available tabs: `ANALYSIS_TAB`, `GPS_TAB`, `VIEW_TAB`, `DRAW_TAB`, `MSS_TAB`.

---

## License

MIT Licence — see [LICENSE.txt](LICENSE.txt).
