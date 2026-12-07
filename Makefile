# 一般的な作業を自動化するMakefileを含めること。以下のルールが必須である（必須のlintに
# は指定されたフラグを含む。検査強化のため--strictを試すことを強く推奨する）。

# • install: pip、uv、pipx、または任意のパッケージマネージャーで依存関係をインストールす
# る。

# • run: メインスクリプトを実行する（例：Pythonインタープリター経由）。

# • debug: Python内蔵デバッガー（例：pdb）でメインスクリプトをデバッグモードで実行す
# る。

# • clean: 一時ファイルやキャッシュ（例：__pycache__、.mypy_cache）を削除し、環境
# を清潔に保つ。

# lint: Execute the commands flake8 . and mypy . --warn-return-any
# --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs
# --check-untyped-defs
# •lint-strict (optional): Execute the commands flake8 . and mypy . --strict

UV = uv
PYTHON = python3
MAIN = flyin.py
MAP ?= maps/easy/01_linear_path.txt
VENV = .venv

.PHONY: install run debug clean clean-all lint lint-strict

install:
	$(UV) sync

# run:
# 	$(UV) run $(MAIN)

# debug:
# 	$(UV) run -m pdb $(MAIN)

run:
	$(UV) run $(MAIN) $(MAP)

debug:
	$(UV) run -m pdb $(MAIN) $(MAP)

clean:
	rm -rf \
	.mypy_cache \
	.pytest_cache \
	__pycache__ \
	*/__pycache__
# 	rm -rf flyin.egg-info

clean-all: clean
	rm -rf $(VENV)
	rm uv.lock

lint:
	$(UV) run flake8 .
	$(UV) run mypy . \
	--warn-return-any \
	--warn-unused-ignores \
	--ignore-missing-imports \
	--disallow-untyped-defs \
	--check-untyped-defs

lint-strict:
	flake8 .
	mypy . --strict
