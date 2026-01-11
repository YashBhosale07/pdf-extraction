"""
Excel generator module for creating multi-sheet Excel files from transaction data.
"""

import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Set

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font
from openpyxl.utils.dataframe import dataframe_to_rows

from app.config import settings


class ExcelGenerator:
    """
    Generates Excel files with one sheet per PART section.
    """

    PART_SHEET_NAMES = {
        "PART-I": "PART_I_TDS",
        "PART-II": "PART_II_TDS_Certificate",
        "PART-III": "PART_III_TDS_Default",
        "PART-IV": "PART_IV_TDS_Refund",
        "PART-V": "PART_V_TDS_Others",
        "PART-VI": "PART_VI_TCS",
        "PART-VII": "PART_VII_TDS_NonResident",
        "PART-VIII": "PART_VIII_TDS_Interest",
        "PART-IX": "PART_IX_Others",
        "PART-X": "PART_X_Summary",
    }

    FIELD_ORDER = [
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
        transactions_by_part: Dict[str, List[Dict]],
        parts_available_fields: Optional[Dict[str, Set[str]]] = None,
    ):
        self.transactions_by_part = transactions_by_part
        self.parts_available_fields = parts_available_fields or {}

    def generate_excel(self) -> str:
        temp_dir = settings.TEMP_DIR or None
        if temp_dir:
            Path(temp_dir).mkdir(parents=True, exist_ok=True)

        temp_file = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".xlsx",
            dir=temp_dir,
        )
        temp_file_path = temp_file.name
        temp_file.close()

        with pd.ExcelWriter(temp_file_path, engine="openpyxl") as writer:
            for part, transactions in self.transactions_by_part.items():
                if not transactions:
                    continue

                df = pd.DataFrame(transactions)
                if df.empty:
                    continue

                sheet_name = self.PART_SHEET_NAMES.get(part, part)[:31]
                df.to_excel(writer, sheet_name=sheet_name, index=False)

        return temp_file_path
