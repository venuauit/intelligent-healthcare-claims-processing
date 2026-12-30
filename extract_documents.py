
import os
from io import BytesIO
from pathlib import Path, PurePosixPath

from dotenv import load_dotenv
from azure.core.credentials import AzureKeyCredential
from azure.ai.documentintelligence import (
    DocumentIntelligenceClient
)
from azure.ai.documentintelligence.models import (
    DocumentAnalysisFeature
)

from blob_storage import (
    list_input_pdfs,
    download_pdf,
    upload_json
)


# 1. Load configuration
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


# 2. Initialize Document Intelligence client
client = DocumentIntelligenceClient(
    endpoint=os.environ[
        "DOCUMENTINTELLIGENCE_ENDPOINT"
    ],
    credential=AzureKeyCredential(
        os.environ["DOCUMENTINTELLIGENCE_KEY"]
    ),
    api_version="2024-11-30"
)


# 3. Analyze PDF from Azure Blob Storage
def analyze_document(blob_name):

    print(f"Processing: {blob_name}")

    # Download PDF into memory
    pdf_bytes = download_pdf(blob_name)

    # Convert binary data into a file-like stream
    with BytesIO(pdf_bytes) as document:

        poller = client.begin_analyze_document(
            model_id="prebuilt-layout",
            body=document,
            content_type="application/octet-stream",
            features=[
                DocumentAnalysisFeature.KEY_VALUE_PAIRS
            ]
        )

        result = poller.result()

    return result


# 4. Generate simplified JSON
def simplify_result(result, file_name):

    extracted_data = {
        "source_file": file_name,
        "model_id": result.model_id,
        "page_count": len(result.pages or []),
        "full_text": result.content,
        "key_value_pairs": [],
        "tables": []
    }

    # Extract key-value pairs
    for pair in result.key_value_pairs or []:

        extracted_data["key_value_pairs"].append({
            "key": (
                pair.key.content if pair.key else None
            ),
            "value": (
                pair.value.content if pair.value else None
            ),
            "confidence": pair.confidence
        })

    # Extract tables
    for table in result.tables or []:

        rows = [
            [""] * table.column_count
            for _ in range(table.row_count)
        ]

        for cell in table.cells:

            rows[cell.row_index][cell.column_index] = (
                cell.content
            )

        extracted_data["tables"].append({
            "row_count": table.row_count,
            "column_count": table.column_count,
            "rows": rows
        })

    return extracted_data


# 5. Process each PDF
def process_document(blob_name):

    result = analyze_document(blob_name)

    # Remove PDF extension while preserving blob path
    file_stem = str(
        PurePosixPath(blob_name).with_suffix("")
    )

    # Upload raw JSON
    raw_json = result.as_dict()

    upload_json(
        raw_json,
        f"raw/{file_stem}_raw.json"
    )

    # Upload simplified JSON
    simplified_json = simplify_result(
        result,
        blob_name
    )

    upload_json(
        simplified_json,
        f"simplified/{file_stem}_simplified.json"
    )


# 6. Main application
def main():

    pdf_files = list_input_pdfs()

    if not pdf_files:
        print("No PDF documents found in Blob Storage.")
        return

    for blob_name in pdf_files:

        try:
            process_document(blob_name)

        except Exception as error:

            print(
                f"Processing failed for {blob_name}: "
                f"{type(error).__name__}"
            )

    print("Document extraction completed.")


if __name__ == "__main__":
    main()
