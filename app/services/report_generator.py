"""
Report Generation Service
Generate PDF and Excel reports for uncertainty calculations and calibrations
"""
import os
from datetime import datetime
from typing import Dict, Optional, List
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter


class ReportGenerator:
    """Generate reports for metrology uncertainty calculations."""

    def __init__(self, reports_folder: str = 'reports'):
        """
        Initialize report generator.

        Args:
            reports_folder: Directory to save generated reports
        """
        self.reports_folder = reports_folder
        if not os.path.exists(reports_folder):
            os.makedirs(reports_folder)

    def generate_uncertainty_budget_pdf(
        self,
        calculation: Dict,
        output_filename: Optional[str] = None
    ) -> str:
        """
        Generate uncertainty budget report in PDF format.

        Args:
            calculation: Uncertainty calculation data
            output_filename: Output filename (auto-generated if not provided)

        Returns:
            Path to generated PDF file
        """
        if not output_filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_filename = f"uncertainty_budget_{timestamp}.pdf"

        filepath = os.path.join(self.reports_folder, output_filename)

        doc = SimpleDocTemplate(
            filepath,
            pagesize=A4,
            rightMargin=20*mm,
            leftMargin=20*mm,
            topMargin=20*mm,
            bottomMargin=20*mm
        )

        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(
            name='TitleCenter',
            parent=styles['Heading1'],
            alignment=TA_CENTER,
            fontSize=16,
            spaceAfter=20
        ))
        styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=styles['Heading2'],
            fontSize=12,
            spaceAfter=10,
            spaceBefore=15
        ))

        story = []

        # Title
        story.append(Paragraph("UNCERTAINTY BUDGET REPORT", styles['TitleCenter']))
        story.append(Spacer(1, 10))

        # Report info
        report_date = datetime.now().strftime('%Y-%m-%d %H:%M')
        story.append(Paragraph(f"<b>Report Date:</b> {report_date}", styles['Normal']))
        story.append(Paragraph(f"<b>Calculation Name:</b> {calculation.get('name', 'N/A')}", styles['Normal']))
        story.append(Paragraph(f"<b>Method:</b> {calculation.get('method', 'GUM')}", styles['Normal']))
        story.append(Spacer(1, 15))

        # Results summary
        story.append(Paragraph("1. Results Summary", styles['SectionHeader']))

        result_value = calculation.get('result_value', 'N/A')
        unit = calculation.get('unit', '')
        combined_u = calculation.get('combined_uncertainty', 0)
        expanded_u = calculation.get('expanded_uncertainty', 0)
        k = calculation.get('coverage_factor', 2)
        p = calculation.get('coverage_probability', 0.95)

        results_data = [
            ['Parameter', 'Value', 'Unit'],
            ['Result Value (y)', f"{result_value}", unit],
            ['Combined Uncertainty u_c(y)', f"{combined_u:.6g}", unit],
            ['Coverage Factor (k)', f"{k:.2f}", ''],
            ['Coverage Probability (p)', f"{p*100:.1f}%", ''],
            ['Expanded Uncertainty (U)', f"{expanded_u:.6g}", unit],
        ]

        results_table = Table(results_data, colWidths=[150, 120, 80])
        results_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        story.append(results_table)
        story.append(Spacer(1, 15))

        # Measurement result expression
        story.append(Paragraph("2. Measurement Result", styles['SectionHeader']))
        if result_value != 'N/A':
            result_text = f"y = ({result_value} ± {expanded_u:.4g}) {unit} (k={k:.1f}, p={p*100:.0f}%)"
        else:
            result_text = f"U = {expanded_u:.4g} {unit} (k={k:.1f}, p={p*100:.0f}%)"
        story.append(Paragraph(result_text, styles['Normal']))
        story.append(Spacer(1, 15))

        # Uncertainty budget table
        story.append(Paragraph("3. Uncertainty Budget", styles['SectionHeader']))

        components = calculation.get('components', [])
        if components:
            budget_header = [
                'Source', 'Type', 'Distribution', 'u(xi)', 'ci',
                '|ci|·u(xi)', 'Contribution %'
            ]
            budget_data = [budget_header]

            for comp in components:
                budget_data.append([
                    comp.get('name', 'Unknown'),
                    comp.get('evaluation_type', 'B'),
                    comp.get('distribution', 'normal'),
                    f"{comp.get('standard_uncertainty', 0):.4g}",
                    f"{comp.get('sensitivity_coefficient', 1):.3g}",
                    f"{comp.get('contribution', 0):.4g}",
                    f"{comp.get('percentage', 0):.1f}%"
                ])

            budget_table = Table(budget_data, colWidths=[90, 40, 70, 60, 50, 70, 70])
            budget_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
            ]))
            story.append(budget_table)

        story.append(Spacer(1, 20))

        # Footer note
        story.append(Paragraph(
            "<i>This report was generated by the Metrology Uncertainty Management System.</i>",
            styles['Normal']
        ))

        doc.build(story)
        return filepath

    def generate_uncertainty_budget_excel(
        self,
        calculation: Dict,
        output_filename: Optional[str] = None
    ) -> str:
        """
        Generate uncertainty budget report in Excel format.

        Args:
            calculation: Uncertainty calculation data
            output_filename: Output filename

        Returns:
            Path to generated Excel file
        """
        if not output_filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_filename = f"uncertainty_budget_{timestamp}.xlsx"

        filepath = os.path.join(self.reports_folder, output_filename)

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Uncertainty Budget"

        # Styles
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        center_align = Alignment(horizontal='center', vertical='center')

        # Title
        ws.merge_cells('A1:G1')
        ws['A1'] = "UNCERTAINTY BUDGET REPORT"
        ws['A1'].font = Font(bold=True, size=16)
        ws['A1'].alignment = center_align

        # Report info
        ws['A3'] = "Report Date:"
        ws['B3'] = datetime.now().strftime('%Y-%m-%d %H:%M')
        ws['A4'] = "Calculation Name:"
        ws['B4'] = calculation.get('name', 'N/A')
        ws['A5'] = "Method:"
        ws['B5'] = calculation.get('method', 'GUM')

        # Results summary
        ws['A7'] = "RESULTS SUMMARY"
        ws['A7'].font = Font(bold=True, size=12)

        results = [
            ('Result Value (y)', calculation.get('result_value', 'N/A'), calculation.get('unit', '')),
            ('Combined Uncertainty u_c(y)', calculation.get('combined_uncertainty', 0), calculation.get('unit', '')),
            ('Coverage Factor (k)', calculation.get('coverage_factor', 2), ''),
            ('Coverage Probability (p)', f"{calculation.get('coverage_probability', 0.95)*100:.1f}%", ''),
            ('Expanded Uncertainty (U)', calculation.get('expanded_uncertainty', 0), calculation.get('unit', '')),
        ]

        for i, (param, value, unit) in enumerate(results, start=8):
            ws[f'A{i}'] = param
            ws[f'B{i}'] = value
            ws[f'C{i}'] = unit

        # Uncertainty budget table
        start_row = 15
        ws[f'A{start_row}'] = "UNCERTAINTY BUDGET"
        ws[f'A{start_row}'].font = Font(bold=True, size=12)

        headers = ['Source', 'Type', 'Distribution', 'u(xi)', 'ci', '|ci|·u(xi)', 'Contribution %']
        for col, header in enumerate(headers, start=1):
            cell = ws.cell(row=start_row+1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.border = thin_border
            cell.alignment = center_align

        # Data rows
        components = calculation.get('components', [])
        for row_idx, comp in enumerate(components, start=start_row+2):
            ws.cell(row=row_idx, column=1, value=comp.get('name', 'Unknown')).border = thin_border
            ws.cell(row=row_idx, column=2, value=comp.get('evaluation_type', 'B')).border = thin_border
            ws.cell(row=row_idx, column=3, value=comp.get('distribution', 'normal')).border = thin_border
            ws.cell(row=row_idx, column=4, value=comp.get('standard_uncertainty', 0)).border = thin_border
            ws.cell(row=row_idx, column=5, value=comp.get('sensitivity_coefficient', 1)).border = thin_border
            ws.cell(row=row_idx, column=6, value=comp.get('contribution', 0)).border = thin_border
            ws.cell(row=row_idx, column=7, value=f"{comp.get('percentage', 0):.1f}%").border = thin_border

        # Adjust column widths
        column_widths = [20, 8, 15, 12, 10, 15, 15]
        for i, width in enumerate(column_widths, start=1):
            ws.column_dimensions[get_column_letter(i)].width = width

        wb.save(filepath)
        return filepath

    def generate_calibration_certificate_pdf(
        self,
        calibration: Dict,
        instrument: Dict,
        output_filename: Optional[str] = None
    ) -> str:
        """
        Generate calibration certificate in PDF format.

        Args:
            calibration: Calibration data
            instrument: Instrument data
            output_filename: Output filename

        Returns:
            Path to generated PDF file
        """
        if not output_filename:
            cert_num = calibration.get('certificate_number', 'UNKNOWN')
            timestamp = datetime.now().strftime('%Y%m%d')
            output_filename = f"calibration_certificate_{cert_num}_{timestamp}.pdf"

        filepath = os.path.join(self.reports_folder, output_filename)

        doc = SimpleDocTemplate(
            filepath,
            pagesize=A4,
            rightMargin=25*mm,
            leftMargin=25*mm,
            topMargin=25*mm,
            bottomMargin=25*mm
        )

        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(
            name='CertTitle',
            parent=styles['Heading1'],
            alignment=TA_CENTER,
            fontSize=18,
            spaceAfter=30
        ))
        styles.add(ParagraphStyle(
            name='CertSection',
            parent=styles['Heading2'],
            fontSize=11,
            spaceAfter=8,
            spaceBefore=15
        ))

        story = []

        # Header
        story.append(Paragraph("CALIBRATION CERTIFICATE", styles['CertTitle']))

        # Certificate number
        cert_num = calibration.get('certificate_number', 'N/A')
        story.append(Paragraph(f"<b>Certificate Number:</b> {cert_num}", styles['Normal']))
        story.append(Spacer(1, 20))

        # Instrument details
        story.append(Paragraph("ITEM UNDER CALIBRATION", styles['CertSection']))
        instrument_data = [
            ['Description:', instrument.get('name', 'N/A')],
            ['Manufacturer:', instrument.get('manufacturer', 'N/A')],
            ['Model:', instrument.get('model', 'N/A')],
            ['Serial Number:', instrument.get('serial_number', 'N/A')],
        ]
        inst_table = Table(instrument_data, colWidths=[120, 300])
        inst_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        story.append(inst_table)
        story.append(Spacer(1, 15))

        # Calibration details
        story.append(Paragraph("CALIBRATION DETAILS", styles['CertSection']))
        cal_data = [
            ['Calibration Date:', calibration.get('calibration_date', 'N/A')],
            ['Next Due Date:', calibration.get('due_date', 'N/A')],
            ['Performed By:', calibration.get('performed_by', 'N/A')],
            ['Laboratory:', calibration.get('laboratory', 'N/A')],
        ]
        cal_table = Table(cal_data, colWidths=[120, 300])
        cal_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        story.append(cal_table)
        story.append(Spacer(1, 15))

        # Reference standard
        if calibration.get('reference_standard'):
            story.append(Paragraph("REFERENCE STANDARD", styles['CertSection']))
            story.append(Paragraph(calibration['reference_standard'], styles['Normal']))
            story.append(Spacer(1, 15))

        # Uncertainty
        story.append(Paragraph("MEASUREMENT UNCERTAINTY", styles['CertSection']))
        uncertainty = calibration.get('uncertainty_value', 0)
        unit = calibration.get('uncertainty_unit', '')
        k = calibration.get('coverage_factor', 2)
        p = calibration.get('coverage_probability', 0.95)

        uncertainty_text = f"U = {uncertainty} {unit} (k = {k}, p = {p*100:.0f}%)"
        story.append(Paragraph(uncertainty_text, styles['Normal']))
        story.append(Spacer(1, 15))

        # Notes
        if calibration.get('notes'):
            story.append(Paragraph("NOTES", styles['CertSection']))
            story.append(Paragraph(calibration['notes'], styles['Normal']))

        story.append(Spacer(1, 40))

        # Signature block
        story.append(Paragraph("_" * 40, styles['Normal']))
        story.append(Paragraph("Authorized Signature", styles['Normal']))
        story.append(Spacer(1, 10))
        story.append(Paragraph(f"Date: {datetime.now().strftime('%Y-%m-%d')}", styles['Normal']))

        doc.build(story)
        return filepath

    def generate_monte_carlo_report_pdf(
        self,
        mc_result: Dict,
        output_filename: Optional[str] = None
    ) -> str:
        """
        Generate Monte Carlo analysis report in PDF format.

        Args:
            mc_result: Monte Carlo simulation results
            output_filename: Output filename

        Returns:
            Path to generated PDF file
        """
        if not output_filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_filename = f"monte_carlo_report_{timestamp}.pdf"

        filepath = os.path.join(self.reports_folder, output_filename)

        doc = SimpleDocTemplate(
            filepath,
            pagesize=A4,
            rightMargin=20*mm,
            leftMargin=20*mm,
            topMargin=20*mm,
            bottomMargin=20*mm
        )

        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(
            name='MCTitle',
            parent=styles['Heading1'],
            alignment=TA_CENTER,
            fontSize=16,
            spaceAfter=20
        ))

        story = []

        # Title
        story.append(Paragraph("MONTE CARLO SIMULATION REPORT", styles['MCTitle']))

        # Simulation info
        story.append(Paragraph(f"<b>Formula:</b> {mc_result.get('formula', 'N/A')}", styles['Normal']))
        story.append(Paragraph(f"<b>Iterations:</b> {mc_result.get('iterations', 0):,}", styles['Normal']))
        story.append(Spacer(1, 15))

        # Statistics
        story.append(Paragraph("STATISTICAL SUMMARY", styles['Heading2']))
        stats = mc_result.get('statistics', {})
        stats_data = [
            ['Statistic', 'Value'],
            ['Mean', f"{stats.get('mean', 0):.6g}"],
            ['Median', f"{stats.get('median', 0):.6g}"],
            ['Standard Deviation', f"{stats.get('standard_deviation', 0):.6g}"],
            ['Minimum', f"{stats.get('min', 0):.6g}"],
            ['Maximum', f"{stats.get('max', 0):.6g}"],
            ['Skewness', f"{stats.get('skewness', 0):.4f}"],
            ['Kurtosis', f"{stats.get('kurtosis', 0):.4f}"],
        ]

        stats_table = Table(stats_data, colWidths=[150, 150])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        story.append(stats_table)
        story.append(Spacer(1, 20))

        # Coverage intervals
        story.append(Paragraph("COVERAGE INTERVALS", styles['Heading2']))
        intervals = mc_result.get('intervals', {})
        interval_data = [['Coverage Level', 'Lower', 'Upper', 'Half-Width']]
        for level, data in intervals.items():
            interval_data.append([
                f"{level}%",
                f"{data.get('lower', 0):.6g}",
                f"{data.get('upper', 0):.6g}",
                f"{data.get('half_width', 0):.6g}"
            ])

        interval_table = Table(interval_data, colWidths=[100, 100, 100, 100])
        interval_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        story.append(interval_table)

        doc.build(story)
        return filepath
