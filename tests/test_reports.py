from app.analysis.result import AnalysisResult
from app.reports.csv_report import export_csv
from app.reports.json_report import export_json
from app.reports.excel_report import export_excel
from app.reports.pdf_report import export_pdf


def test_reports(tmp_path):
    result = AnalysisResult("id", "hash", "image", "image", "INCONCLUSIVE", None, "INCONCLUSIVE", "unavailable")
    assert export_csv(result, tmp_path / "report.csv").is_file()
    assert export_json(result, tmp_path / "report.json").is_file()
    assert export_excel(result, tmp_path / "report.xlsx").is_file()
    assert export_pdf(result, tmp_path / "report.pdf").is_file()