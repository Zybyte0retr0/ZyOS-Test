# Entradas públicas. A receita da imagem reside somente em zyos-core/Makefile.
CORE := zyos-core
DRIVER := python3 scripts/core-build.py
VERSION := $(shell $(DRIVER) version)
ISO := dist/ZyOS-Core-$(VERSION)-x86_64.iso
BROWSER ?= chromium

.PHONY: all version setup core iso inspect run run-uefi test test-core test-web test-package web kit clean
all: core
version:
	@echo "$(VERSION)"
setup:
	$(DRIVER) setup
core:
	$(MAKE) -C $(CORE) binaries
iso:
	$(MAKE) -C $(CORE) all
	$(DRIVER) iso
inspect:
	$(DRIVER) inspect
run: iso
	$(DRIVER) bios
run-uefi: iso
	$(DRIVER) uefi
web:
	python3 -IS web/build.py
test: test-core test-web
test-package: iso
	python3 scripts/core-check.py
test-core: test-package
	python3 tests/hybrid.py --firmware BIOS --iso "$(ISO)"
	python3 tests/hybrid.py --firmware UEFI --iso "$(ISO)"
	$(MAKE) -C $(CORE) verify
	$(DRIVER) inspect
	python3 tests/core-session.py --firmware BIOS --iso "$(ISO)"
	python3 tests/core-session.py --firmware UEFI --iso "$(ISO)"
test-web: web
	python3 tests/web-integration.py --output dist/web-tests --browser $(BROWSER)
kit: test-core
	cd $(CORE) && python3 tools/kit.py
	cp "$(CORE)/build/ZyOS-Core-$(VERSION)-QEMU.zip" dist/
clean:
	$(MAKE) -C $(CORE) clean
	rm -f "$(ISO)" dist/ElTorito.txt dist/SHA256SUMS.txt dist/build.json
