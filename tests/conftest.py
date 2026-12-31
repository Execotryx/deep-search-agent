"""Keep every test workspace outside any checkout that could supply duplicate skills."""

from pathlib import Path
from tempfile import TemporaryDirectory

import pytest


@pytest.fixture
def tmp_path():
    with TemporaryDirectory(prefix="deep-search-") as directory:
        yield Path(directory)
