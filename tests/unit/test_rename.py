from pathlib import Path

import pytest
from scripts.rename_service import rename_tree


def test_rename_replaces_template_token(tmp_path: Path) -> None:
    readme = tmp_path / "README.md"
    readme.write_text("service template-backend-service\n", encoding="utf-8")
    changed = rename_tree(tmp_path, "procurement-norden-api")
    assert changed == [readme]
    assert "procurement-norden-api" in readme.read_text(encoding="utf-8")
    assert "template-backend-service" not in readme.read_text(encoding="utf-8")


def test_rename_rejects_the_template_name(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        rename_tree(tmp_path, "template-backend-service")
