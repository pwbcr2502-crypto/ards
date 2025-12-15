import csv
import aiofiles
from typing import List, Dict, Any, AsyncIterator
import asyncio
import os


class CSVGenerator:
    """
    Streaming CSV generator for memory-efficient large dataset handling
    """

    def __init__(self, file_path: str, delimiter: str = ',', quotechar: str = '"'):
        self.file_path = file_path
        self.delimiter = delimiter
        self.quotechar = quotechar

    async def generate(self, data_stream: AsyncIterator[List[Dict[str, Any]]]) -> str:
        """
        Generate CSV file from streaming data

        Args:
            data_stream: Async iterator yielding chunks of row data

        Returns:
            Path to generated CSV file
        """
        # Ensure directory exists
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)

        # Track if header has been written
        header_written = False
        columns = []

        async with aiofiles.open(self.file_path, mode='w', encoding='utf-8', newline='') as f:
            # Process data in chunks
            async for chunk in data_stream:
                if not chunk:
                    continue

                # Write header on first chunk
                if not header_written:
                    columns = list(chunk[0].keys())
                    await self._write_header(f, columns)
                    header_written = True

                # Write data rows
                await self._write_rows(f, chunk, columns)

        return self.file_path

    async def _write_header(self, file_handle, columns: List[str]):
        """Write CSV header"""
        header_line = self._format_csv_row(columns)
        await file_handle.write(header_line + '\n')

    async def _write_rows(self, file_handle, rows: List[Dict[str, Any]], columns: List[str]):
        """Write CSV data rows"""
        lines = []

        for row_data in rows:
            values = []
            for column in columns:
                value = row_data.get(column)

                # Convert value to string
                if value is None:
                    values.append('')
                else:
                    values.append(str(value))

            line = self._format_csv_row(values)
            lines.append(line)

        # Write all lines at once
        await file_handle.write('\n'.join(lines) + '\n')

        # Yield control periodically
        await asyncio.sleep(0)

    def _format_csv_row(self, values: List[str]) -> str:
        """Format a row of values as CSV string"""
        formatted_values = []

        for value in values:
            # Escape quotes by doubling them
            if self.quotechar in value:
                value = value.replace(self.quotechar, self.quotechar * 2)

            # Quote if contains delimiter, quote char, or newline
            if self.delimiter in value or self.quotechar in value or '\n' in value or '\r' in value:
                value = f'{self.quotechar}{value}{self.quotechar}'

            formatted_values.append(value)

        return self.delimiter.join(formatted_values)


async def generate_csv_from_stream(
    file_path: str,
    data_stream: AsyncIterator[List[Dict[str, Any]]],
    delimiter: str = ',',
    quotechar: str = '"'
) -> str:
    """
    Convenience function to generate CSV file from streaming data

    Args:
        file_path: Output file path
        data_stream: Async iterator yielding chunks of row data
        delimiter: CSV delimiter character
        quotechar: CSV quote character

    Returns:
        Path to generated CSV file
    """
    generator = CSVGenerator(file_path, delimiter, quotechar)
    return await generator.generate(data_stream)
