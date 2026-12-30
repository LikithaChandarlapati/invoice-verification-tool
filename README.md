# The Invoice That Almost Got Paid: Invoice Verification Tool

## The Problem, in My Own Words

The purpose of this project is to help a city council accounts clerk review supplier invoices before making payment decisions. The tool extracts invoice information from PDF files, checks important details, and highlights missing or inconsistent information that requires human review.

## Questions I Asked and Questions I'd Still Ask

No direct answers were received from the fictional city council. I would ask:

- What invoice formats and languages are commonly received?
- Are there specific GST rules or invoice validation policies?
- Should invoice records be stored for future reference?
- How should duplicate invoices be handled across different sessions?
- Are there any additional fields that must be checked before an invoice is recorded?

## Assumptions I Made

- The uploaded documents are supplier invoice PDFs, including scanned PDFs.
- The tool is for invoice verification, not payment approval.
- A human clerk makes the final approval decision.
- Text extraction is attempted first, and OCR is used when the PDF does not contain sufficient readable text.
- GST calculations are checked using the rate stated on the invoice.
- Users can correct extracted information when necessary.
- Verification checks can only be recorded when no validation errors or warnings remain.
- Duplicate detection is limited to the current application session because persistent database storage is not implemented.

## What I Built and How to Run It

I built a Streamlit-based Invoice Verification Tool using Python.

### Main Features

- Upload supplier invoice PDFs.
- Extract invoice information using PDF text extraction.
- Use OCR for scanned PDF documents.
- Extract vendor name, invoice number, dates, subtotal, GST, and total.
- Review and edit extracted line items.
- Check missing information and calculation mismatches.
- Disable recording when validation errors or warnings remain.
- Display verification results for human review.

### Technologies Used

- Python
- Streamlit
- pdfplumber
- PyMuPDF
- Tesseract OCR
- pytesseract
- Pandas
- Pillow

### How to Run Locally

1. Install Python.
2. Install Tesseract OCR.
3. Clone or download this repository.
4. Install the required Python packages:

   ```bash
   pip install -r requirements.txt
   ```

5. Run the application:

   ```bash
   streamlit run app.py
   ```

## How I Checked It Works

I tested the application using five fictional supplier invoice PDFs, including text-based and scanned invoices.

The tests covered:

- Correct extraction from a normal invoice.
- OCR extraction from a scanned invoice, including manual correction of line items.
- Detection of an incorrect invoice total.
- Detection of a missing invoice number.
- Detection of an incorrect GST amount.

For the scanned invoice, OCR did not extract all line items correctly. I compared the extracted information with the original invoice, manually corrected the line items, and reran the validation checks.

Detailed test scenarios, results, and observations are available in [Verification_Log.md](https://github.com/LikithaChandarlapati/invoice-verification-tool/blob/main/Verification_Log.md).

The questions and assumptions considered during development are documented in [Questions_and_Assumptions.md](https://github.com/LikithaChandarlapati/invoice-verification-tool/blob/main/Questions_and_Assumptions.md).

## How I Used AI Tools

I used AI tools as development assistance during this project. I used them to understand the requirements, plan the application, get assistance with code development and debugging, and prepare project documentation.

### ChatGPT

**Purpose:** Understanding the assignment, application planning, Python code development, debugging, testing guidance, and project documentation.

**Conversation:** [View ChatGPT Development and Review Conversation](https://chatgpt.com/share/6b33b5ad-ca78-83ec-82c4-e98d62adb9a8)

### Claude

**Purpose:** Generating two fictional supplier invoice PDFs for additional testing, covering a missing invoice number and an incorrect GST amount.

**Conversation:** [View Claude Conversation](https://claude.ai/share/27836e07-8f00-40d2-ba5a-90014ff73c59)

### AI-Assisted Development Transcript

The [AI_Tool_Transcript.pdf](https://github.com/LikithaChandarlapati/invoice-verification-tool/blob/main/AI_Tool_Transcript.pdf) provides a summary of the AI-assisted development process, including the tools used, development activities, testing, and my contributions.

I ran the application locally, tested the invoice files, reviewed the extracted results, and corrected issues during development.

## What I'd Do Next With More Time

- Improve OCR accuracy for different invoice layouts.
- Support more invoice formats.
- Improve automatic line-item extraction.
- Add database storage and persistent duplicate detection.
- Add user authentication and access controls.
- Deploy the application online.

## Demo

[Watch the Invoice Verification Tool Demo Video](https://drive.google.com/file/d/1dVDg9rZugRdMcpGawwa3a72VkfiIt7wV/view?usp=sharing)
