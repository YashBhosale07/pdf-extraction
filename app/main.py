"""
FastAPI application for parsing Form-26AS data and generating Excel reports.
"""

import tempfile
import os
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from app.parser import Form26ASParser
from app.excel_generator import ExcelGenerator
from app.config import settings

app = FastAPI(
    title=settings.APP_NAME,
    description="Parse Form-26AS data files and generate Excel reports",
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/upload")
async def upload_and_process_file(
    file: UploadFile = File(...),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
):
    if not file.filename or not file.filename.lower().endswith(".txt"):
        raise HTTPException(status_code=400, detail="Only .txt files are supported")

    content = await file.read()
    if len(content) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=400, detail="File too large")

    parsed_start_date = (
        datetime.strptime(start_date, "%Y-%m-%d")
        if start_date
        else settings.START_DATE
    )
    parsed_end_date = (
        datetime.strptime(end_date, "%Y-%m-%d")
        if end_date
        else settings.END_DATE
    )

    if parsed_start_date > parsed_end_date:
        raise HTTPException(status_code=400, detail="Invalid date range")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".txt") as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    parser = Form26ASParser(
        file_path=tmp_path,
        start_date=parsed_start_date,
        end_date=parsed_end_date,
    )
    transactions = parser.parse_file()

    excel = ExcelGenerator(transactions)
    excel_path = excel.generate_excel()

    return StreamingResponse(
        open(excel_path, "rb"),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": "attachment; filename=form26as_report.xlsx"
        },
    )
