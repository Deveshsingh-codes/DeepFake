from PIL import Image

from app.analysis.image_analyzer import analyze_image


def test_image_analysis(tmp_path):
    path = tmp_path / "sample.png"
    Image.new("RGB", (80, 80), "white").save(path)
    result = analyze_image(path, tmp_path / "models")
    assert result.file_type == "image"
    assert result.evidence["dimensions"] == [80, 80]