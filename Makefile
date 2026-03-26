# ---------------------------------------------------------------------------
# Makefile for KADAS plugin development
# Adjust PLUGIN_NAME to match your plugin's package folder name.
# ---------------------------------------------------------------------------

PLUGIN_NAME = myplugin

PYTHON      = python3
PYRCC5      = pyrcc5
PYLUPDATE   = pylupdate5
LRELEASE    = lrelease

SRC_FILES   = $(shell find $(PLUGIN_NAME) -name "*.py")
UI_FILES    = $(shell find $(PLUGIN_NAME) -name "*.ui")
TS_FILES    = $(shell find $(PLUGIN_NAME)/i18n -name "*.ts" 2>/dev/null)
# Supported locales: en, it_IT, fr_FR, de_CH

# ---------------------------------------------------------------------------
# Default target
# ---------------------------------------------------------------------------
.PHONY: all
all: compile

# ---------------------------------------------------------------------------
# Compile Qt resources (resources.qrc → resources_rc.py)
# ---------------------------------------------------------------------------
.PHONY: compile
compile:
	@echo "Compiling Qt resources..."
	@if exist $(PLUGIN_NAME)\resources\resources.qrc ( \
		$(PYRCC5) $(PLUGIN_NAME)/resources/resources.qrc -o $(PLUGIN_NAME)/resources/resources_rc.py \
	) else ( \
		echo "No resources.qrc found, skipping." \
	)

# ---------------------------------------------------------------------------
# Compile translations (.ts → .qm)
# ---------------------------------------------------------------------------
.PHONY: transcompile
transcompile:
	@echo "Compiling translations..."
	@for ts in $(TS_FILES); do \
		$(LRELEASE) $$ts; \
	done

# ---------------------------------------------------------------------------
# Update translation source files from Python sources
# ---------------------------------------------------------------------------
.PHONY: transup
transup:
	@echo "Updating translation source files..."
	$(PYLUPDATE) $(SRC_FILES) -ts $(TS_FILES)

# ---------------------------------------------------------------------------
# Lint with flake8
# ---------------------------------------------------------------------------
.PHONY: lint
lint:
	flake8 $(PLUGIN_NAME) --max-line-length=120 --exclude=resources_rc.py

# ---------------------------------------------------------------------------
# Build a distributable ZIP (excludes dev/build artefacts)
# ---------------------------------------------------------------------------
.PHONY: zip
zip: compile transcompile
	@echo "Building distribution ZIP..."
	zip -r $(PLUGIN_NAME).zip $(PLUGIN_NAME)/ \
		--exclude "*.pyc" \
		--exclude "*/__pycache__/*" \
		--exclude "*.ts"
	@echo "Created $(PLUGIN_NAME).zip"

# ---------------------------------------------------------------------------
# Remove compiled files
# ---------------------------------------------------------------------------
.PHONY: clean
clean:
	@find $(PLUGIN_NAME) -name "*.pyc" -delete
	@find $(PLUGIN_NAME) -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null; true
	@find $(PLUGIN_NAME)/i18n -name "*.qm" -delete 2>/dev/null; true
	@echo "Cleaned."
