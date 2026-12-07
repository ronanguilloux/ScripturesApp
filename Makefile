.PHONY: setup install test clean macos rebuild ngrok run build-index app app-status icon

# Default shell
SHELL := /bin/bash

# Venv config
VENV_DIR = .venv
UV = uv

# grc_odycy_joint_sm wheel — upstream filename uses 'any' as version (invalid
# PEP 427). Download once to /tmp under the real version name so uv accepts it.
GRC_WHL_URL   = https://huggingface.co/chcaa/grc_odycy_joint_sm/resolve/main/grc_odycy_joint_sm-any-py3-none-any.whl
GRC_WHL_FIXED = /tmp/grc_odycy_joint_sm-0.7.0-py3-none-any.whl

# Targets
setup: clean
	$(UV) venv $(VENV_DIR)

install: setup
	$(UV) pip install -r requirements.txt
	@if [ ! -f "$(GRC_WHL_FIXED)" ]; then \
		echo "Downloading grc_odycy_joint_sm wheel..."; \
		curl -fsSL -o $(GRC_WHL_FIXED) "$(GRC_WHL_URL)"; \
	fi
	$(UV) pip install --no-deps $(GRC_WHL_FIXED)
	@echo "Running tests..."
	@$(MAKE) test

test:
	PYTHONPATH=. $(VENV_DIR)/bin/pytest

macos:
	@if [ ! -d "$(VENV_DIR)" ]; then \
		echo "Virtual environment not found. Installing dependencies..."; \
		$(MAKE) install; \
	fi
	@echo "Running macOS application..." 
	cd macos && swift build && swift run
	@echo "macos app running."

rebuild:
	rm -rf macos/.build
	@$(MAKE) macos	

clean:
	rm -rf $(VENV_DIR)

build-index:
	PYTHONPATH=. $(VENV_DIR)/bin/python scripts/build/build_greek_index.py

ngrok:
	@echo "Starting ngrok tunnel..."
	ngrok http http://localhost:8000
	@echo "webservice running."

# The app starts uvicorn and ngrok itself.
run: macos

# Spotlight-launchable bundle (Cmd+Space → Scriptures)
APP        = $(HOME)/Applications/Scriptures.app
BUNDLE_ID  = local.scriptures.BibleApp
LSREGISTER = /System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister

# The installed binary is a real file target: Make rebuilds only when Swift sources,
# Info.plist or the icon are newer than the last install (Python is run live, not bundled).
# ponytail: mtime-based; a git checkout may trigger one needless rebuild.
APP_BIN = $(APP)/Contents/MacOS/BibleApp
APP_SRC = $(shell find macos/Sources -type f) macos/Package.swift macos/Info.plist macos/AppIcon.icns

app: $(APP_BIN)

app-status:
	@$(MAKE) -s -q "$(APP_BIN)" && echo "Scriptures.app is up to date" \
	  || echo "Swift sources changed since last install: run make app"

$(APP_BIN): $(APP_SRC)
	cd macos && swift build -c release
	rm -rf "$(APP)" && mkdir -p "$(APP)/Contents/MacOS" "$(APP)/Contents/Resources"
	cp macos/.build/release/BibleApp "$(APP)/Contents/MacOS/"
	cp macos/Sources/BibleApp/Resources/bible_books.json macos/AppIcon.icns "$(APP)/Contents/Resources/"
	cp macos/Info.plist "$(APP)/Contents/"
	defaults write $(BUNDLE_ID) ScripturesApp_ServerPath "$(CURDIR)"
	$(LSREGISTER) -f "$(APP)"
	@echo "Installed $(APP). Cmd+Space → Scriptures"

# Regenerates macos/AppIcon.icns (committed; only needed after editing the script)
icon:
	rm -rf /tmp/AppIcon.iconset && mkdir /tmp/AppIcon.iconset
	swift scripts/build/make_icon.swift /tmp/AppIcon.png
	for s in 16 32 128 256 512; do \
		sips -z $$s $$s /tmp/AppIcon.png --out /tmp/AppIcon.iconset/icon_$${s}x$${s}.png >/dev/null; \
		sips -z $$((s*2)) $$((s*2)) /tmp/AppIcon.png --out /tmp/AppIcon.iconset/icon_$${s}x$${s}@2x.png >/dev/null; \
	done
	iconutil -c icns /tmp/AppIcon.iconset -o macos/AppIcon.icns
