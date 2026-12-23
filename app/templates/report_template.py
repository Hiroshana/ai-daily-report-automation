from datetime import datetime
from html import escape
from zoneinfo import ZoneInfo

from app.core.config import settings


def build_html_report(
    headers: list[str],
    rows: list[list[str]],
    summary: str,
    total_rows: int,
) -> str:

    report_date = datetime.now(ZoneInfo(settings.APP_TIMEZONE)).strftime("%d %B %Y")

    header_html = "".join(
        f'<th style="padding:12px; text-align:left; '
        f'background:#17365d; color:#ffffff;">'
        f"{escape(str(header))}</th>"
        for header in headers
    )

    rows_html = ""

    for row in rows:

        cells = "".join(
            f'<td style="padding:12px; '
            f'border-bottom:1px solid #e2e8f0;">'
            f'{escape(str(row[index])) if index < len(row) else ""}'
            f"</td>"
            for index in range(len(headers))
        )

        rows_html += f"<tr>{cells}</tr>"

    safe_summary = escape(summary).replace("\n", "<br>")

    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport"
              content="width=device-width, initial-scale=1.0">
        <title>Daily Business Report</title>
    </head>

    <body style="margin:0; padding:20px;
                 background:#f1f5f9;
                 font-family:Arial,sans-serif;
                 color:#334155;">

        <div style="max-width:760px; margin:auto;
                    background:#ffffff;
                    border:1px solid #e2e8f0;">

            <div style="background:#17365d;
                        color:#ffffff; padding:25px;">

                <p style="font-size:12px;">
                    AI DAILY REPORT AUTOMATION
                </p>

                <h1 style="margin:10px 0;">
                    Daily Business Report
                </h1>

                <p>{report_date}</p>
            </div>

            <div style="padding:25px;">

                <table style="width:100%;
                              border-collapse:collapse;">
                    <tr>
                        <td style="width:50%; padding:20px;
                                   background:#eff6ff;">
                            Total records
                            <h2 style="color:#17365d;">
                                {total_rows}
                            </h2>
                        </td>

                        <td style="width:50%; padding:20px;
                                   background:#ecfdf5;">
                            New records
                            <h2 style="color:#047857;">
                                {len(rows)}
                            </h2>
                        </td>
                    </tr>
                </table>

                <h2 style="color:#17365d;">
                    AI Executive Summary
                </h2>

                <div style="font-size:14px;
                            line-height:1.8;">
                    {safe_summary}
                </div>

                <h2 style="color:#17365d;
                           margin-top:30px;">
                    New Spreadsheet Records
                </h2>

                <table style="width:100%;
                              border-collapse:collapse;
                              font-size:14px;">
                    <thead>
                        <tr>{header_html}</tr>
                    </thead>

                    <tbody>
                        {rows_html}
                    </tbody>
                </table>

            </div>

            <div style="background:#f8fafc;
                        padding:20px;
                        text-align:center;
                        font-size:12px;
                        color:#64748b;">

                Automatically generated using Python
                and Gemini AI.<br>

                AI-generated summaries should be
                reviewed for accuracy.

            </div>
        </div>

    </body>
    </html>
    """