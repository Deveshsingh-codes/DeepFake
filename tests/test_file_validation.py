import pytest

from app.utils.file_utils import validate_media


def test_file_validation(tmp_path):
    path = tmp_path / "sample.png"
    path.write_bytes(b"test")
    assert validate_media(path, {".png"}) == path.resolve()
    with pytest.raises(ValueError):
        validate_media(path, {".jpg"})