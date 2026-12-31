
import os
import json
from pathlib import Path

from dotenv import load_dotenv
from azure.identity import AzureCliCredential
from azure.storage.blob import (
    BlobServiceClient,
    ContentSettings
)


# 1. Load environment variables
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


# 2. Read storage configuration
ACCOUNT_URL = os.environ["AZURE_STORAGE_ACCOUNT_URL"]

INPUT_CONTAINER = os.environ[
    "AZURE_STORAGE_INPUT_CONTAINER"
]

OUTPUT_CONTAINER = os.environ[
    "AZURE_STORAGE_OUTPUT_CONTAINER"
]


# 3. Authenticate using Azure CLI login
credential = AzureCliCredential()

blob_service_client = BlobServiceClient(
    account_url=ACCOUNT_URL,
    credential=credential
)


# 4. Initialize container clients
input_container_client = (
    blob_service_client.get_container_client(
        INPUT_CONTAINER
    )
)

output_container_client = (
    blob_service_client.get_container_client(
        OUTPUT_CONTAINER
    )
)


# 5. List input PDF documents
def list_input_pdfs():

    return [
        blob.name
        for blob in input_container_client.list_blobs()
        if blob.name.lower().endswith(".pdf")
    ]


# 6. Download PDF into memory
def download_pdf(blob_name):

    blob_client = input_container_client.get_blob_client(
        blob_name
    )

    return blob_client.download_blob().readall()


# 7. Upload JSON to the output container
def upload_json(data, blob_name):

    json_data = json.dumps(
        data,
        indent=4,
        ensure_ascii=False
    ).encode("utf-8")

    blob_client = output_container_client.get_blob_client(
        blob_name
    )

    blob_client.upload_blob(
        json_data,
        overwrite=True,
        content_settings=ContentSettings(
            content_type="application/json"
        )
    )

    print(f"Uploaded: {blob_name}")


# 8. Download JSON from output container
def download_json(blob_name):

    blob_client = output_container_client.get_blob_client(
        blob_name
    )

    json_data = blob_client.download_blob().readall()

    return json.loads(json_data.decode("utf-8"))


# 9. List simplified JSON documents
def list_simplified_json():

    return [
        blob.name
        for blob in output_container_client.list_blobs(
            name_starts_with="simplified/"
        )
        if blob.name.endswith("_simplified.json")
    ]

def upload_pdf(pdf_bytes, blob_name):

    blob_client = input_container_client.get_blob_client(
        blob_name
    )

    blob_client.upload_blob(
        pdf_bytes,
        overwrite=False,
        content_settings=ContentSettings(
            content_type="application/pdf"
        )
    )

    return blob_client.url
