"""
utils/export.py
----------------
Builds downloadable Excel and PDF reports from transaction data.
Both functions return raw bytes so pages can hand them straight to
st.download_button without writing a temp file to disk.
"""

import io
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle


def export_transactions_to_excel(transactions: list[dict], summary: dict, title: str = "Transaction Report") -> bytes:
    """
    transactions: list of dicts with keys date, category, type, amount, payment_method, source, remarks
    summary: dict with keys total_income, total_expense, net
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "Transactions"

    header_fill = PatternFill(start_color="1C1F2B", end_color="1C1F2B", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    title_font = Font(size=14, bold=True)

    ws["A1"] = title
    ws["A1"].font = title_font
    ws["A2"] = f"Generated: {datetime.now():%Y-%m-%d %H:%M}"
    ws["A3"] = f"Total Income: {summary.get('total_income', 0):,.2f}"
    ws["A4"] = f"Total Expense: {summary.get('total_expense', 0):,.2f}"
    ws["A5"] = f"Net: {summary.get('net', 0):,.2f}"

    headers = ["Date", "Category", "Type", "Amount", "Payment Method", "Source", "Remarks"]
    header_row = 7
    for col_idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=header_row, column=col_idx, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    for row_idx, t in enumerate(transactions, start=header_row + 1):
        ws.cell(row=row_idx, column=1, value=t["date"].strftime("%Y-%m-%d %H:%M") if hasattr(t["date"], "strftime") else str(t["date"]))
        ws.cell(row=row_idx, column=2, value=t.get("category", ""))
        ws.cell(row=row_idx, column=3, value=t.get("type", ""))
        ws.cell(row=row_idx, column=4, value=t.get("amount", 0))
        ws.cell(row=row_idx, column=5, value=t.get("payment_method", ""))
        ws.cell(row=row_idx, column=6, value=t.get("source", ""))
        ws.cell(row=row_idx, column=7, value=t.get("remarks", "") or "")

    widths = [18, 20, 10, 12, 16, 20, 30]
    for i, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = width

    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


def export_transactions_to_pdf(transactions: list[dict], summary: dict, title: str = "Transaction Report") -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.6 * inch, bottomMargin=0.6 * inch)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleStyle", parent=styles["Title"], fontSize=18, spaceAfter=6)
    meta_style = ParagraphStyle("MetaStyle", parent=styles["Normal"], textColor=colors.grey, spaceAfter=12)

    elements = [
        Paragraph(title, title_style),
        Paragraph(f"Generated: {datetime.now():%Y-%m-%d %H:%M}", meta_style),
        Paragraph(
            f"Total Income: {summary.get('total_income', 0):,.2f}  |  "
            f"Total Expense: {summary.get('total_expense', 0):,.2f}  |  "
            f"Net: {summary.get('net', 0):,.2f}",
            meta_style,
        ),
        Spacer(1, 12),
    ]

    table_data = [["Date", "Category", "Type", "Amount", "Method", "Source"]]
    for t in transactions:
        date_str = t["date"].strftime("%Y-%m-%d") if hasattr(t["date"], "strftime") else str(t["date"])
        table_data.append([
            date_str,
            t.get("category", ""),
            t.get("type", ""),
            f"{t.get('amount', 0):,.2f}",
            t.get("payment_method", "") or "",
            t.get("source", "") or "",
        ])

    table = Table(table_data, repeatRows=1, colWidths=[0.9 * inch, 1.5 * inch, 0.7 * inch, 0.9 * inch, 1.1 * inch, 1.4 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1c1f2b")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cccccc")),
        ("ALIGN", (3, 1), (3, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    elements.append(table)

    doc.build(elements)
    return buffer.getvalue()
