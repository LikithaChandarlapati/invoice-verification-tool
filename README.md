# The Invoice That Almost Got Paid: Invoice Verification Tool

## The problem, in my words

The purpose of this project is to help a city council accounts clerk review supplier invoices before making payment decisions. The tool extracts invoice information from PDF files, checks important details, and highlights missing or inconsistent information that requires human review.

## Questions I asked (and the answers), and questions I'd still ask

No direct answers were received from the fictional city council. I would ask:

- What invoice formats and languages are commonly received?
- Are there specific GST rules or invoice validation policies?
- Should invoice records be stored for future reference?
- How should duplicate invoices be handled across different sessions?

## Assumptions I made

- The uploaded documents are supplier invoice PDFs.
- The tool is for invoice verification, not payment approval.
- A human clerk makes the final approval decision.
- GST calculations are checked using the rate stated on the invoice.
- Users can correct extracted information when necessary.
- Duplicate detection is limited to the current application session.

## What I built and how to run it

I built a Streamlit-based Invoice Verification Tool using Python.

Main features:
- Upload supplier invoice PDFs.
- Extract invoice information using PDF text extraction.
- Use OCR for scanned PDF documents.
- Extract vendor name, invoice number, dates, subtotal, GST, and total.
- Review and edit extracted line items.
- Check missing information and calculation mismatches.
- Display verification results for human review.

### Technologies used

- Python
- Streamlit
- pdfplumber
- PyMuPDF
- Tesseract OCR
- pytesseract
- Pandas
- Pillow

### How to run locally

1. Install Python.
2. Install Tesseract OCR.
3. Clone or download this repository.
4. Install the required Python packages:

   `pip install -r requirements.txt`

5. Run the application:

   `streamlit run app.py`

## How I checked it works

I tested the application using five fictional supplier invoice PDFs, including text-based and scanned invoices.

The tests covered:
- Correct extraction from a normal invoice.
- OCR extraction from a scanned invoice, including manual correction of line items.
- Detection of an incorrect invoice total.
- Detection of a missing invoice number.
- Detection of an incorrect GST amount.

Detailed results are available in `Verification_Log.md`.

## How I used AI tools

I used ChatGPT to understand the requirements, plan the application, generate and revise code, troubleshoot issues, and prepare test cases and documentation.

I ran the application locally, tested the invoice files, reviewed the extracted results, and corrected issues during development.

I used ChatGPT to understand the requirements, plan the application, generate and revise code, troubleshoot issues, and prepare test cases and documentation.

I ran the application locally, tested the invoice files, reviewed the extracted results, and corrected issues during development.

The AI-assisted development conversation is included in `AI_Tool_Transcript.pdf` as evidence of how AI tools were used during the project.


## What I'd do next with more time

- Improve OCR accuracy for different invoice layouts.
- Support more invoice formats.
- Improve automatic line-item extraction.
- Add database storage and persistent duplicate detection.
- Add user authentication and access controls.
- Deploy the application online.

## Demo

Demo video: To be added.
