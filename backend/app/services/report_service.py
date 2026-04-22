from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import textwrap

from PIL import Image, ImageDraw, ImageFont, ImageOps

try:
    from ..core.taxonomy import get_material_display_label
    from ..db.session import open_connection
    from ..schemas.report import ReportDetails
except ImportError:
    from core.taxonomy import get_material_display_label
    from db.session import open_connection
    from schemas.report import ReportDetails


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_STORAGE_ROOT = ROOT / "storage"


class ReportServiceError(Exception):
    pass


class ReportNotFoundError(ReportServiceError):
    pass


@dataclass(frozen=True, slots=True)
class AnalysisReportPayload:
    analysis_id: int
    user_id: int
    source_type: str
    source_image_path: str
    annotated_image_path: str | None
    counts: dict[str, int]
    detections: tuple[dict[str, object], ...]
    model_version: str | None
    created_at: str | None


class ReportService:
    def __init__(
        self,
        *,
        database_url: str,
        storage_root: Path | None = None,
        project_root: Path | None = None,
    ) -> None:
        self.database_url = database_url
        self.storage_root = storage_root or DEFAULT_STORAGE_ROOT
        self.project_root = project_root or ROOT
        self.reports_root = self.storage_root / "reports"
        self.reports_root.mkdir(parents=True, exist_ok=True)

    def get_or_create_report(self, user_id: int, analysis_id: int) -> ReportDetails:
        analysis = self._load_analysis_payload(user_id=user_id, analysis_id=analysis_id)

        with open_connection(self.database_url) as connection:
            row = connection.execute(
                """
                SELECT id, analysis_id, report_path, format, created_at
                FROM reports
                WHERE analysis_id = ?
                ORDER BY id DESC
                LIMIT 1
                """,
                (analysis_id,),
            ).fetchone()

            if row and self._resolve_absolute_path(row["report_path"]).is_file():
                return self._report_from_row(row)

            report_path = self._build_report_path(user_id=user_id, analysis_id=analysis_id)
            self._render_pdf(analysis=analysis, target_path=report_path)
            relative_report_path = self._to_relative_project_path(report_path)

            if row:
                connection.execute(
                    """
                    UPDATE reports
                    SET report_path = ?, format = 'pdf'
                    WHERE id = ?
                    """,
                    (relative_report_path, row["id"]),
                )
                connection.commit()
                refreshed = connection.execute(
                    """
                    SELECT id, analysis_id, report_path, format, created_at
                    FROM reports
                    WHERE id = ?
                    """,
                    (row["id"],),
                ).fetchone()
                return self._report_from_row(refreshed)

            cursor = connection.execute(
                """
                INSERT INTO reports (analysis_id, report_path, format)
                VALUES (?, ?, 'pdf')
                """,
                (analysis_id, relative_report_path),
            )
            report_id = int(cursor.lastrowid)
            connection.commit()
            created_row = connection.execute(
                """
                SELECT id, analysis_id, report_path, format, created_at
                FROM reports
                WHERE id = ?
                """,
                (report_id,),
            ).fetchone()
            return self._report_from_row(created_row)

    def get_report_file_bytes(self, user_id: int, analysis_id: int) -> tuple[ReportDetails, bytes]:
        report = self.get_or_create_report(user_id=user_id, analysis_id=analysis_id)
        file_path = self._resolve_absolute_path(report.report_path)
        if not file_path.is_file():
            raise ReportNotFoundError("Arquivo de relatorio nao encontrado.")
        return report, file_path.read_bytes()

    def _load_analysis_payload(self, *, user_id: int, analysis_id: int) -> AnalysisReportPayload:
        with open_connection(self.database_url) as connection:
            row = connection.execute(
                """
                SELECT
                    id,
                    user_id,
                    source_type,
                    source_image_path,
                    annotated_image_path,
                    counts_json,
                    detections_json,
                    model_version,
                    created_at
                FROM analyses
                WHERE id = ? AND user_id = ?
                """,
                (analysis_id, user_id),
            ).fetchone()

        if not row:
            raise ReportNotFoundError("Analise nao encontrada para gerar relatorio.")

        counts_raw = json.loads(row["counts_json"] or "{}")
        detections_raw = json.loads(row["detections_json"] or "[]")
        return AnalysisReportPayload(
            analysis_id=int(row["id"]),
            user_id=int(row["user_id"]),
            source_type=row["source_type"],
            source_image_path=row["source_image_path"],
            annotated_image_path=row["annotated_image_path"],
            counts={str(key): int(value) for key, value in counts_raw.items()},
            detections=tuple(detections_raw),
            model_version=row["model_version"],
            created_at=row["created_at"],
        )

    def _build_report_path(self, *, user_id: int, analysis_id: int) -> Path:
        target_dir = self.reports_root / f"user_{user_id:06d}"
        target_dir.mkdir(parents=True, exist_ok=True)
        return target_dir / f"analysis_{analysis_id:06d}_report.pdf"

    def _render_pdf(self, *, analysis: AnalysisReportPayload, target_path: Path) -> None:
        pages = self._build_report_pages(analysis)
        pages[0].save(
            target_path,
            format="PDF",
            save_all=True,
            append_images=pages[1:],
            resolution=150.0,
        )

    def _build_report_pages(self, analysis: AnalysisReportPayload) -> list[Image.Image]:
        title_font = self._load_font(size=32)
        section_font = self._load_font(size=22)
        text_font = self._load_font(size=18)

        first_page = Image.new("RGB", (1240, 1754), "white")
        draw = ImageDraw.Draw(first_page)
        y = 80

        y = self._draw_text(draw, "ECO Vida - Relatorio de Analise", 80, y, title_font)
        y += 20

        header_lines = (
            f"Analise: {analysis.analysis_id}",
            f"Usuario: {analysis.user_id}",
            f"Origem: {self._humanize_source_type(analysis.source_type)}",
            f"Gerado em: {analysis.created_at or 'n/d'}",
            f"Modelo: {analysis.model_version or 'n/d'}",
        )
        for line in header_lines:
            y = self._draw_wrapped_text(draw, line, 80, y, text_font, max_width=1080)

        y += 20
        y = self._draw_text(draw, "Resumo por material", 80, y, section_font)
        y += 10

        if analysis.counts:
            for label, count in self._sorted_counts(analysis.counts):
                y = self._draw_wrapped_text(
                    draw,
                    f"- {get_material_display_label(label)}: {count}",
                    100,
                    y,
                    text_font,
                    max_width=1060,
                )
        else:
            y = self._draw_wrapped_text(
                draw,
                "- Nao foi detectado nenhum lixo nesta imagem.",
                100,
                y,
                text_font,
                max_width=1060,
            )

        annotated_image = self._load_preview_image(analysis.annotated_image_path or analysis.source_image_path)
        if annotated_image is not None:
            y += 30
            y = self._draw_text(draw, "Imagem analisada", 80, y, section_font)
            y += 20
            preview = ImageOps.contain(annotated_image, (960, 720))
            first_page.paste(preview, (80, y))

        pages = [first_page]
        pages.extend(self._build_detection_pages(analysis=analysis, section_font=section_font, text_font=text_font))
        return pages

    def _build_detection_pages(
        self,
        *,
        analysis: AnalysisReportPayload,
        section_font: ImageFont.ImageFont | ImageFont.FreeTypeFont,
        text_font: ImageFont.ImageFont | ImageFont.FreeTypeFont,
    ) -> list[Image.Image]:
        lines: list[str] = []
        if not analysis.detections:
            lines.append("Nenhuma deteccao detalhada foi registrada nesta analise.")
        else:
            for index, item in enumerate(analysis.detections, start=1):
                label = get_material_display_label(str(item.get("label", "desconhecido")))
                confidence = float(item.get("conf", 0.0))
                bbox = item.get("bbox", [])
                lines.append(
                    f"{index}. {label} | confianca {confidence:.2f} | bbox {bbox}"
                )

        wrapped_lines: list[str] = []
        for line in lines:
            wrapped = textwrap.wrap(line, width=72) or [line]
            wrapped_lines.extend(wrapped)

        pages: list[Image.Image] = []
        while wrapped_lines:
            page = Image.new("RGB", (1240, 1754), "white")
            draw = ImageDraw.Draw(page)
            y = 80
            y = self._draw_text(draw, "Detalhamento das deteccoes", 80, y, section_font)
            y += 30

            while wrapped_lines and y < 1640:
                line = wrapped_lines.pop(0)
                y = self._draw_wrapped_text(draw, line, 100, y, text_font, max_width=1060)

            pages.append(page)

        return pages

    def _load_preview_image(self, relative_path: str | None) -> Image.Image | None:
        if not relative_path:
            return None

        absolute_path = self._resolve_absolute_path(relative_path)
        if not absolute_path.is_file():
            return None

        with Image.open(absolute_path) as image:
            return image.convert("RGB")

    def _load_font(self, *, size: int):
        try:
            return ImageFont.truetype("DejaVuSans.ttf", size=size)
        except OSError:
            return ImageFont.load_default()

    def _draw_text(self, draw: ImageDraw.ImageDraw, text: str, x: int, y: int, font) -> int:
        draw.text((x, y), text, fill="black", font=font)
        return y + self._line_height(draw, text, font) + 8

    def _draw_wrapped_text(
        self,
        draw: ImageDraw.ImageDraw,
        text: str,
        x: int,
        y: int,
        font,
        *,
        max_width: int,
    ) -> int:
        for line in self._wrap_by_pixels(draw, text, font, max_width=max_width):
            draw.text((x, y), line, fill="black", font=font)
            y += self._line_height(draw, line, font) + 6
        return y

    def _wrap_by_pixels(self, draw: ImageDraw.ImageDraw, text: str, font, *, max_width: int) -> list[str]:
        words = text.split()
        if not words:
            return [""]

        lines: list[str] = []
        current = words[0]
        for word in words[1:]:
            candidate = f"{current} {word}"
            if self._text_width(draw, candidate, font) <= max_width:
                current = candidate
            else:
                lines.append(current)
                current = word
        lines.append(current)
        return lines

    def _text_width(self, draw: ImageDraw.ImageDraw, text: str, font) -> int:
        bbox = draw.textbbox((0, 0), text, font=font)
        return bbox[2] - bbox[0]

    def _line_height(self, draw: ImageDraw.ImageDraw, text: str, font) -> int:
        bbox = draw.textbbox((0, 0), text or "Ag", font=font)
        return bbox[3] - bbox[1]

    def _sorted_counts(self, counts: dict[str, int]) -> list[tuple[str, int]]:
        return sorted(counts.items(), key=lambda item: get_material_display_label(item[0]))

    def _humanize_source_type(self, source_type: str) -> str:
        return "Camera" if source_type == "camera" else "Upload"

    def _report_from_row(self, row) -> ReportDetails:
        file_path = Path(row["report_path"])
        return ReportDetails(
            id=int(row["id"]),
            analysis_id=int(row["analysis_id"]),
            report_path=row["report_path"],
            format=row["format"],
            file_name=file_path.name,
            mime_type="application/pdf",
            created_at=row["created_at"],
        )

    def _resolve_absolute_path(self, relative_or_absolute_path: str) -> Path:
        path = Path(relative_or_absolute_path)
        return path if path.is_absolute() else self.project_root / relative_or_absolute_path

    def _to_relative_project_path(self, absolute_path: Path) -> str:
        try:
            return absolute_path.relative_to(self.project_root).as_posix()
        except ValueError:
            return str(absolute_path)
