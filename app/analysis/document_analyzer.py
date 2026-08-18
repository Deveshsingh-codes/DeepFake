from __future__ import annotations

from pathlib import Path
import tempfile

from app.analysis.image_analyzer import analyze_image
from app.analysis.document_forensics import analyze_document_consistency
from app.analysis.ocr_analyzer import extract_text
from app.analysis.result import AnalysisResult
from app.utils.file_utils import sha256_file


def analyze_document(path: str | Path, model_directory: str | Path) -> AnalysisResult:
    source = Path(path).expanduser().resolve()
    if source.suffix.lower() == ".pdf":
        try:
            import pymupdf
        except ImportError as error:
            raise ValueError("PDF component unavailable. Install the optional PyMuPDF dependency.") from error
        with pymupdf.open(source) as document:
            if not document.page_count:
                raise ValueError("The PDF contains no pages")
            page = document.load_page(0)
            pixmap = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)
            with tempfile.TemporaryDirectory(prefix="truthlens-pdf-") as temporary:
                rendered = Path(temporary) / "page.png"
                pixmap.save(str(rendered))
                result = analyze_image(rendered, model_directory)
                ocr = extract_text(rendered)
                result.evidence["source_document"] = str(source.name)
                result.file_hash = sha256_file(source)
    else:
        result = analyze_image(source, model_directory)
        ocr = extract_text(source)
    result.file_type = "document"
    result.analysis_type = "document"
    result.evidence["ocr"] = ocr
    document_forensics = analyze_document_consistency(Path(path), str(ocr.get("text", "")))
    result.evidence["document_forensics"] = document_forensics
    result.evidence["document_notice"] = "Visual, OCR, metadata, and forensic consistency analysis only. No government database verification."
    if not ocr["available"]:
        result.limitations.append(str(ocr["message"]))
    result.signals.append("Document classification is heuristic; template and OCR evidence require review")
    result.signals.extend(document_forensics["signals"])
    if document_forensics["anomaly_score"] is not None and document_forensics["anomaly_score"] >= 0.4:
        result.risk_score = min(100, round((result.risk_score or 0) * 0.7 + float(document_forensics["anomaly_score"]) * 30))
        result.risk_level = "LOW" if result.risk_score < 25 else "MODERATE" if result.risk_score < 50 else "HIGH" if result.risk_score < 75 else "VERY HIGH"
        if result.risk_score >= 50 and result.evidence.get("model_score") is not None:
            result.assessment = "SUSPICIOUS"
    return result