"""
Parser module for Form-26AS data files.
Handles line-by-line parsing, PART detection, and transaction extraction.
"""

from datetime import datetime
from typing import Dict, List, Optional
from collections import defaultdict
import re

from app.config import settings


class Form26ASParser:
    """
    Parses Form-26AS data files with ^ delimiter.
    Extracts transactional rows from multiple PART sections.
    """

    REQUIRED_FIELDS = [
        "Deductor Name",
        "TAN",
        "Section",
        "Transaction Date",
        "Booking Status",
        "Booking Date",
        "Remarks",
        "Amount Paid / Credited or Debited",
        "Tax Deducted / Collected",
        "Tax Deposited",
    ]

    def __init__(
        self,
        file_path: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ):
        self.file_path = file_path
        self.start_date = start_date or settings.START_DATE
        self.end_date = end_date or settings.END_DATE

        self.current_part: Optional[str] = None
        self.column_headers: Dict[str, List[str]] = {}
        self.transactions_by_part: Dict[str, List[Dict]] = defaultdict(list)
        self.date_column_index: Dict[str, int] = {}

        self.current_deductor_name: Optional[str] = None
        self.current_tan: Optional[str] = None
        self.part4_transaction_date: Optional[str] = None
        self.parts_available_fields: Dict[str, set] = {}

    def parse_file(self) -> Dict[str, List[Dict]]:
        parts_with_deductor_rows = {
            "PART-I",
            "PART-II",
            "PART-IV",
            "PART-VI",
        }

        with open(self.file_path, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue

                part_match = self._detect_part_section(line)
                if part_match:
                    self.current_part = part_match
                    self.column_headers[self.current_part] = []
                    self.date_column_index[self.current_part] = -1
                    self.current_deductor_name = None
                    self.current_tan = None
                    self.part4_transaction_date = None
                    continue

                if not self.current_part:
                    continue

                fields = [f.strip() for f in line.split("^")]

                # Header detection
                if self._is_header_row(fields):
                    self.column_headers[self.current_part] = fields
                    self.parts_available_fields[self.current_part] = set(fields)
                    self._detect_date_column(self.current_part, fields)
                    continue

                # Deductor summary rows
                if self.current_part in parts_with_deductor_rows:
                    self._extract_deductor_info(fields)

                transaction = self._extract_transaction(fields)
                if transaction:
                    self.transactions_by_part[self.current_part].append(transaction)

        return self.transactions_by_part

    def _detect_part_section(self, line: str) -> Optional[str]:
        match = re.match(r"\^?(PART-[IVX]+)", line)
        return match.group(1) if match else None

    def _is_header_row(self, fields: List[str]) -> bool:
        return any("Date" in f or "Amount" in f for f in fields)

    def _detect_date_column(self, part: str, headers: List[str]) -> None:
        for idx, header in enumerate(headers):
            if "Transaction Date" in header or "Date" in header:
                self.date_column_index[part] = idx
                return

    def _extract_deductor_info(self, fields: List[str]) -> None:
        if len(fields) >= 2:
            self.current_deductor_name = fields[0] or self.current_deductor_name
            self.current_tan = fields[1] or self.current_tan

    def _extract_transaction(self, fields: List[str]) -> Optional[Dict]:
        if not self.current_part or self.current_part not in self.column_headers:
            return None

        headers = self.column_headers[self.current_part]
        record = dict(zip(headers, fields))

        record["Deductor Name"] = self.current_deductor_name
        record["TAN"] = self.current_tan
        record["Section"] = self.current_part

        return record
