
import logging
import re
import time

from uuid import uuid4
from pathlib import PurePosixPath

from fastapi import (
    FastAPI,
    File,
    UploadFile,
    HTTPException
)

from blob_storage import (
    upload_pdf,
    download_json
)

from extract_documents import (
    process_document as extract_document
)

from enhance_documents import (
    process_document as enhance_document
)


# 1. Initialize logging
logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


# 2. Initialize FastAPI application
app = FastAPI(
    title="Intelligent Healthcare Claims Processing API",
    description=(
        "Extract structured healthcare claim information "
        "from CMS-1500 and UB-04 PDF documents using "
        "Azure Document Intelligence and Azure OpenAI."
    ),
    version="1.0.0"
)


# 3. Maximum PDF size for this POC
MAX_FILE_SIZE = 4 * 1024 * 1024


# 4. Health check endpoint
@app.get("/health")
def health_check():

    return {
        "status": "running",
        "service": "Healthcare Claims Processing API"
    }


# 5. Healthcare document processing endpoint
@app.post("/api/claims/extract")
def extract_claim(
    file: UploadFile = File(...)
):

    start_time = time.perf_counter()

    # Validate filename
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is missing."
        )

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=415,
            detail="Only PDF files are supported."
        )

    # Read uploaded PDF
    pdf_bytes = file.file.read(MAX_FILE_SIZE + 1)

    if not pdf_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    if len(pdf_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="PDF exceeds the 4 MB file size limit."
        )

    # Basic PDF signature validation
    if not pdf_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=415,
            detail="Invalid PDF content."
        )

    # Generate a unique processing ID
    processing_id = uuid4().hex

    # Sanitize filename
    original_name = PurePosixPath(
        file.filename.replace("\\", "/")
    ).name

    safe_name = re.sub(
        r"[^A-Za-z0-9._-]",
        "_",
        original_name
    )

    # Unique input blob path
    blob_name = f"{processing_id}/{safe_name}"

    # Generate output blob paths
    file_stem = str(
        PurePosixPath(blob_name).with_suffix("")
    )

    raw_blob = f"raw/{file_stem}_raw.json"

    simplified_blob = (
        f"simplified/{file_stem}_simplified.json"
    )

    enhanced_blob = (
        f"enhanced/{file_stem}_enhanced.json"
    )

    stage = "upload_pdf"

    try:

        # Step 1: Upload PDF to Azure Blob Storage
        logger.info(
            "Uploading PDF. Processing ID: %s",
            processing_id
        )

        upload_pdf(
            pdf_bytes,
            blob_name
        )

        # Step 2: Document Intelligence extraction
        stage = "document_intelligence"

        logger.info(
            "Starting Document Intelligence extraction."
        )

        extract_document(blob_name)

        # Step 3: Azure OpenAI enhancement
        stage = "azure_openai"

        logger.info(
            "Starting Azure OpenAI enhancement."
        )

        enhance_document(simplified_blob)

        # Step 4: Retrieve enhanced output
        stage = "verify_output"

        enhanced_data = download_json(
            enhanced_blob
        )

        validation = enhanced_data.get(
            "validation", {}
        )

        processing_time = round(
            time.perf_counter() - start_time,
            2
        )

        # Step 5: Return API response
        return {
            "processing_id": processing_id,
            "status": "COMPLETED",
            "input_file": safe_name,

            "document_type": enhanced_data.get(
                "claim", {}
            ).get("document_type"),

            "validation_status": validation.get(
                "status"
            ),

            "processing_time_seconds": processing_time,

            "input_blob": {
                "container": "healthcare-input",
                "path": blob_name
            },

            "output_blobs": {
                "container": "healthcare-output",
                "raw_json": raw_blob,
                "simplified_json": simplified_blob,
                "enhanced_json": enhanced_blob
            }
        }

    except Exception as error:

        logger.error(
            "Processing failed. ID=%s Stage=%s ErrorType=%s",
            processing_id,
            stage,
            type(error).__name__
        )

        raise HTTPException(
            status_code=500,
            detail={
                "processing_id": processing_id,
                "status": "FAILED",
                "failed_stage": stage
            }
        ) from None
