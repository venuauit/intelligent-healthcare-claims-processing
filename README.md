
# Intelligent Healthcare Claims Processing

An AI-powered healthcare claims document processing application that automates data extraction from CMS-1500 and UB-04 claim forms using Azure AI Document Intelligence, Azure OpenAI, Azure Blob Storage, and Python FastAPI.

## Project Overview

Healthcare payer organizations process large volumes of claim documents containing patient, provider, diagnosis, procedure, insurance, and billing information.

This application leverages Azure AI services to extract healthcare claims data from PDF documents, transform the extracted information into structured JSON, and prepare it for downstream database storage and healthcare system integration.

## Business Objectives

- Automate healthcare claims document processing.
- Reduce dependency on traditional PDF processing tools.
- Minimize manual data entry and processing errors.
- Standardize extracted healthcare claims information.
- Enable integration with healthcare payer platforms such as TriZetto QNXT.
- Establish a foundation for Generative AI and intelligent claims automation.

## Architecture

## Solution Architecture

```mermaid
flowchart TD
    A["Client / Swagger UI / Postman"]
    B["FastAPI Endpoint<br/>Upload CMS-1500 / UB-04 PDF"]
    C["Azure Blob Storage - Input"]
    D["extract_documents.py"]
    E["Azure AI Document Intelligence<br/>[OCR and Document Analysis,<br/>Text and Table Extraction,<br/>Claim Information Extraction]"]
    F["Raw JSON"]
    G["Simplified JSON"]
    H["enhance_documents.py"]
    I["Azure OpenAI<br/>Data Enhancement<br/>Data Normalization"]
    J["healthcare_schema.py<br/>Standardized Claim Schema"]
    K["Enhanced JSON"]
    L["Azure Blob Storage - Output"]
    M["FastAPI Response"]

    A --> B
    B --> C
    C --> D
    D <--> E
    D --> F
    D --> G
    G --> H
    H <--> I
    J --> H
    H --> K
    F --> L
    G --> L
    K --> L
    L --> M
```

- REST API Layer (main.py) — Exposes a REST API endpoint (FastAPI) to receive CMS-1500 and UB-04 healthcare claim documents, orchestrates the end-to-end document processing workflow, and returns the processing results to the client.
- Azure Blob Storage (blob_storage.py) — Manages retrieval of input healthcare claim documents and storage of generated JSON files.
- Document Extraction (extract_documents.py) — Leverages Azure AI Document Intelligence to analyze CMS-1500 and UB-04 documents, extract healthcare claims information, and generate raw and simplified JSON outputs.
- Document Enhancement (enhance_documents.py) — Leverages Azure OpenAI to enhance, normalize, and transform extracted healthcare claims information into structured data.
- Healthcare Schema (healthcare_schema.py) — Defines a standardized data structure for representing patient, provider, insurance, diagnosis, procedure, and billing information.
- Output Storage — Persists raw, simplified, and enhanced JSON files in Azure Blob Storage for downstream consumption.
- Downstream Integration — Enables integration of structured claims data with healthcare databases and payer administration platforms such as TriZetto QNXT.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python FastAPI | Expose endpoint to upload Medical claim PDF and extract data in JSON format |
| Python | Application development and orchestration |
| Azure AI Document Intelligence | Document analysis, OCR and data extraction |
| Azure OpenAI | Intelligent data enhancement and normalization |
| Azure Blob Storage | Input document and output JSON storage |
| JSON | Structured healthcare data representation |
| REST APIs | Integration with Azure AI services |
| Visual Studio Code | Development environment |
| GitHub | Source code management and version control |
| Swagger UI / Postman | API Testing |
```

## Application Workflow

1. Invoke the FastAPI endpoint to upload CMS-1500 or UB-04 healthcare claim documents to Azure Blob Storage.
2. Retrieve input PDF documents using the Python application.
3. Submit documents to Azure AI Document Intelligence for analysis.
4. Extract text, tables, and relevant healthcare claims information.
5. Generate raw JSON from the document analysis response.
6. Transform extracted information into simplified JSON.
7. Enhance and normalize extracted information using Azure OpenAI.
8. Map the information to a standardized healthcare claims schema.
9. Store generated JSON files in Azure Blob Storage.
10. Make structured data available for downstream database and healthcare system integration.
11. API Response returned with extracted JSON information

## Repository Structure

```text
intelligent-healthcare-claims-processing/
├── main.py
├── blob_storage.py
├── extract_documents.py
├── enhance_documents.py
├── healthcare_schema.py
├── .env.example
├── .gitignore
├── requirements.txt
├── LICENSE
└── README.md
```

## Prerequisites

```text
- Python 3.10 or later
- FastAPI (Develop Rest API endpoints)
- Uvicorn (Host and execute the FastAPI application)
- Pydantic (API request and response validation)
- Microsoft Azure subscription
- Azure AI Document Intelligence resource
- Azure OpenAI resource and model deployment
- Azure Storage Account
- Git
- Visual Studio Code (optional)
- SwaggerUI (Automatically generated interactive API documentation)
```

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/venuauit/intelligent-healthcare-claims-processing.git
cd YOUR-REPOSITORY
```

### 2. Create a Python virtual environment

```bash
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a local `.env` file using `.env.example` as a template. Configure the required Azure Document Intelligence, Azure OpenAI, and Azure Blob Storage settings.

### 5. Run the API

Run the document extraction module:

```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
# → starts uvicorn on API_HOST:API_PORT (127.0.0.1:8000)
```
### 6. Test the API

You can use Swagger UI / Postman to send a request to endpoint /api/claims/extract with the input PDF. 
Alternatively, you can use PowerShell and curl:

curl.exe -X POST "http://127.0.0.1:8000/api/claims/extract" -F "file=@C:\HealthcareAI\input\UB_04.pdf"

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | /health | Liveness probe |
| GET | /docs | Swagger UI |
| POST | /api/claims/extract | PDF Processing endpoint |
```
### Expected Rest API Response

{
  "processing_id": "bdb88b8d987f4fffa37e9de5d900f1fe",
  "status": "COMPLETED",
  "input_file": "sampleUB-04_inpatient.pdf",
  "document_type": "UB-04",
  "validation_status": "REVIEW_REQUIRED",
  "processing_time_seconds": 32.34,
  "input_blob": {
    "container": "healthcare-input",
    "path": "bdb88b8d987f4fffa37e9de5d900f1fe/sampleUB-04_inpatient.pdf"
  },
  "output_blobs": {
    "container": "healthcare-output",
    "raw_json": "raw/bdb88b8d987f4fffa37e9de5d900f1fe/sampleUB-04_inpatient_raw.json",
    "simplified_json": "simplified/bdb88b8d987f4fffa37e9de5d900f1fe/sampleUB-04_inpatient_simplified.json",
    "enhanced_json": "enhanced/bdb88b8d987f4fffa37e9de5d900f1fe/sampleUB-04_inpatient_enhanced.json"
  }
}

## Sample Structured JSON Output

The following example illustrates a simplified healthcare claims JSON structure using synthetic data.

```json
{
    "source_file": "bdb88b8d987f4fffa37e9de5d900f1fe/sampleUB-04_inpatient.pdf",
    "model_deployment": "gpt-4.1-mini",
    "claim": {
        "document_type": "UB-04",
        "claim_type": "Institutional",
        "patient": {
            "name": "MEMBER, IM A",
            "date_of_birth": "1975-09-25",
            "sex": "M",
            "account_number": "03 7654321",
            "medical_record_number": null
        },
        "insurance": {
            "insured_name": "SAME",
            "insured_id": "1234567890",
            "payer_name": "T19 Medicaid",
            "policy_number": null
        },
        "provider": {
            "billing_provider_name": "IM BILLING HOSPITAL 1 W. WILSON ANYTOWN WI 55555-1234",
            "billing_provider_npi": "0111111110"
        },
        "diagnosis_codes": [
            {
                "pointer": null,
                "code": "9661"
            },
            {
                "pointer": null,
                "code": "78039"
            },
            {
                "pointer": null,
                "code": "72989"
            },
            {
                "pointer": null,
                "code": "7813"
            },
            {
                "pointer": null,
                "code": "43820"
            },
            {
                "pointer": null,
                "code": "43811"
            }
        ],
        "service_lines": [
            {
                "service_from_date": "2011-05-08",
                "service_to_date": "2011-05-20",
                "procedure_code": null,
                "revenue_code": "0120",
                "place_of_service": null,
                "diagnosis_pointer": null,
                "units": "4.0",
                "charge": null
            },
            {
                "service_from_date": "2011-05-08",
                "service_to_date": "2011-05-20",
                "procedure_code": null,
                "revenue_code": "0250",
                "place_of_service": null,
                "diagnosis_pointer": null,
                "units": "19.0",
                "charge": null
            }            
        ],
        "admission": {
            "admission_date": "2011-05-08",
            "statement_from_date": "2011-05-08",
            "statement_to_date": "2011-09-08",
            "discharge_status": "01",
            "type_of_bill": "111"
        },
        "billing": {
            "total_charge": null,
            "amount_paid": null,
            "currency": "USD"
        },
        "extraction_warnings": [
            "Service line charges are missing",
            "Some procedure codes and HCPCS codes are missing or unreadable",
            "Diagnosis pointers to service lines are missing",
            "Non-covered charges and total charges amounts are missing"
        ]
    },
    "validation": {
        "status": "REVIEW_REQUIRED",
        "issues": [
            "Service line charges are missing",
            "Some procedure codes and HCPCS codes are missing or unreadable",
            "Diagnosis pointers to service lines are missing",
            "Non-covered charges and total charges amounts are missing",
            "Total claim charge is missing or invalid.",
            "One or more service charges are invalid."
        ]
    },
    "token_usage": {
        "input_tokens": 4889,
        "output_tokens": 765
    }
}
```

### Environment Variables

| Environment variable | Purpose |
|---|---|
| `DOCUMENTINTELLIGENCE_ENDPOINT` | Azure Document Intelligence service endpoint |
| `DOCUMENTINTELLIGENCE_KEY` | Authentication key for Document Intelligence |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI service endpoint |
| `AZURE_OPENAI_KEY` | Authentication key for Azure OpenAI |
| `AZURE_OPENAI_DEPLOYMENT` | GPT model deployment for structured data extraction |
| `AZURE_STORAGE_ACCOUNT_URL` | Azure Blob Storage account endpoint |
| `AZURE_STORAGE_INPUT_CONTAINER` | Container for input healthcare PDFs |
| `AZURE_STORAGE_OUTPUT_CONTAINER` | Container for raw, simplified and enhanced JSON files |

## Disclaimer

This application is a personal proof of concept developed for educational and demonstration purposes. It is not intended for production claims adjudication or clinical decision-making.

Only synthetic healthcare documents and sample data should be used for public demonstrations.

## License

Refer to the LICENSE file for licensing information.

## Author

Venugopal Subramanian

Senior Cloud and Software Engineer | Healthcare Technology | Azure AI | Generative AI | Intelligent Automation
