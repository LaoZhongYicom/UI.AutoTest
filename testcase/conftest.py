import pytest
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent

@pytest.fixture(scope="session")
def locators():
    attribute_dict_path = ROOT / "pages" / "attributes.yml"
    if not attribute_dict_path.exists():
        raise FileNotFoundError(f"该文件不存在{attribute_dict_path}")
    data = yaml.safe_load(attribute_dict_path.read_text(encoding="utf-8")) or {}
    if not isinstance(data,dict):
        raise ValueError("yaml里面不是字典")
    return data
    
@pytest.fixture(scope="session")
def finder():
    f = Finder()
    return f
