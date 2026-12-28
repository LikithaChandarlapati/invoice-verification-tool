# Verification Log

This log records the testing performed on the Invoice Verification Tool using five fictional supplier invoice PDFs.

## Test 1 – Normal Text-Based Invoice

- **File:** sample-invoice.pdf
- **Extraction method:** Text extraction
- **Scenario:** Normal invoice containing vendor details, invoice number, dates, line items, subtotal, GST, and total.
- **Expected result:** Extract invoice details and pass the verification checks.
- **Actual result:** Details and line items were extracted successfully. Verification checks passed.
- **Status:** Passed.

## Test 2 – Scanned Invoice (OCR)

- **File:** scanned_test_invoice.pdf
- **Extraction method:** OCR using Tesseract.
- **Scenario:** Image-based scanned invoice.
- **Expected result:** Extract invoice details and line items from the scanned document.
- **Actual result:** OCR extracted the main invoice details, but line items were not extracted correctly. I manually entered the line items and corrected the information. Verification checks passed after correction.
- **Status:** Passed after manual correction. OCR line-item extraction needs improvement.

## Test 3 – Incorrect Total Amount

- **File:** test_invoice_3_total_mismatch.pdf
- **Extraction method:** Text extraction.
- **Scenario:** Invoice containing an incorrect total amount.
- **Expected result:** Detect the mismatch between subtotal plus GST and the stated total.
- **Actual result:** The application flagged the error: Total Due does not match Subtotal + GST. Expected 1534.00.
- **Status:** Passed – mismatch detected correctly.

## Test 4 – Missing Invoice Number

- **File:** fictional_test_invoice_04.pdf
- **Extraction method:** Text extraction.
- **Scenario:** Invoice intentionally contains no invoice number.
- **Expected result:** Flag the missing invoice number and require human review.
- **Actual result:** The application displayed: Missing invoice number.
- **Status:** Passed – missing information detected correctly.

## Test 5 – Incorrect GST Amount

- **File:** fictional_test_invoice_05.pdf
- **Extraction method:** Text extraction.
- **Scenario:** Invoice states GST at 18%, but the GST amount is incorrect.
- **Expected result:** Detect the mismatch between the stated GST rate and GST amount.
- **Actual result:** The application displayed: GST amount does not match the stated rate. Expected approximately 360.00.
- **Status:** Passed – GST mismatch detected correctly.

## Overall Testing Summary

- Total test cases: 5
- Normal text-based invoice: Successful.
- Scanned invoice: Main details extracted; line items required manual correction.
- Incorrect total: Detected.
- Missing invoice number: Detected.
- Incorrect GST amount: Detected.

**Conclusion:** The application successfully handled the tested invoice scenarios and identified the intentional errors. Scanned invoice line-item extraction remains a limitation. All verification results require human review; the application does not approve or pay invoices.