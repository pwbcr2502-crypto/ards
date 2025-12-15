import xlsxwriter
from typing import List, Dict, Any, AsyncIterator
import asyncio
import os
from datetime import datetime


class ExcelGenerator:
    """
    Streaming Excel generator using xlsxwriter with constant memory mode
    Efficiently handles large datasets without loading everything into memory
    """

    def __init__(self, file_path: str):
        self.file_path = file_path
        self.workbook = None
        self.worksheet = None
        self.current_row = 0

    async def generate(self, data_stream: AsyncIterator[List[Dict[str, Any]]], sheet_name: str = "Report") -> str:
        """
        Generate Excel file from streaming data

        Args:
            data_stream: Async iterator yielding chunks of row data
            sheet_name: Name of the worksheet

        Returns:
            Path to generated Excel file
        """
        # Ensure directory exists
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)

        # Create workbook with constant_memory mode for streaming
        self.workbook = xlsxwriter.Workbook(
            self.file_path,
            {
                'constant_memory': True,
                'strings_to_numbers': False,
                'strings_to_urls': False
            }
        )

        self.worksheet = self.workbook.add_worksheet(sheet_name[:31])  # Excel max sheet name is 31 chars

        # Create formats
        header_format = self.workbook.add_format({
            'bold': True,
            'bg_color': '#4472C4',
            'font_color': 'white',
            'border': 1
        })

        date_format = self.workbook.add_format({'num_format': 'yyyy-mm-dd'})
        datetime_format = self.workbook.add_format({'num_format': 'yyyy-mm-dd hh:mm:ss'})

        # Track if header has been written
        header_written = False
        columns = []

        # Process data in chunks
        async for chunk in data_stream:
            if not chunk:
                continue

            # Write header on first chunk
            if not header_written:
                columns = list(chunk[0].keys())
                self._write_header(columns, header_format)
                header_written = True

            # Write data rows
            await self._write_rows(chunk, columns, date_format, datetime_format)

        # Close workbook
        self.workbook.close()

        return self.file_path

    def _write_header(self, columns: List[str], header_format):
        """Write header row"""
        for col_idx, column in enumerate(columns):
            self.worksheet.write(0, col_idx, column, header_format)

        # Set column widths
        for col_idx in range(len(columns)):
            self.worksheet.set_column(col_idx, col_idx, 15)

        self.current_row = 1

    async def _write_rows(self, rows: List[Dict[str, Any]], columns: List[str],
                          date_format, datetime_format):
        """Write data rows"""
        for row_data in rows:
            for col_idx, column in enumerate(columns):
                value = row_data.get(column)

                # Handle different data types
                if value is None:
                    self.worksheet.write(self.current_row, col_idx, '')
                elif isinstance(value, datetime):
                    # Determine if it has time component
                    if value.hour == 0 and value.minute == 0 and value.second == 0:
                        self.worksheet.write_datetime(self.current_row, col_idx, value, date_format)
                    else:
                        self.worksheet.write_datetime(self.current_row, col_idx, value, datetime_format)
                elif isinstance(value, (int, float)):
                    self.worksheet.write_number(self.current_row, col_idx, value)
                elif isinstance(value, bool):
                    self.worksheet.write_boolean(self.current_row, col_idx, value)
                else:
                    # Convert to string
                    self.worksheet.write(self.current_row, col_idx, str(value))

            self.current_row += 1

            # Yield control periodically to avoid blocking
            if self.current_row % 1000 == 0:
                await asyncio.sleep(0)

    async def add_summary_sheet(self, summary_data: Dict[str, Any]):
        """Add a summary sheet with metadata"""
        summary_sheet = self.workbook.add_worksheet("Summary")

        bold_format = self.workbook.add_format({'bold': True})

        row = 0
        for key, value in summary_data.items():
            summary_sheet.write(row, 0, key, bold_format)
            summary_sheet.write(row, 1, str(value))
            row += 1

        summary_sheet.set_column(0, 0, 20)
        summary_sheet.set_column(1, 1, 40)


async def generate_excel_from_stream(
    file_path: str,
    data_stream: AsyncIterator[List[Dict[str, Any]]],
    sheet_name: str = "Report",
    summary: Dict[str, Any] = None
) -> str:
    """
    Convenience function to generate Excel file from streaming data

    Args:
        file_path: Output file path
        data_stream: Async iterator yielding chunks of row data
        sheet_name: Name of the worksheet
        summary: Optional summary metadata to add

    Returns:
        Path to generated Excel file
    """
    generator = ExcelGenerator(file_path)
    result_path = await generator.generate(data_stream, sheet_name)

    if summary:
        await generator.add_summary_sheet(summary)

    return result_path
