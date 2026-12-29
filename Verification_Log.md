# Verification Log

This log records the testing performed on the Invoice Verification Tool using five fictional supplier invoice PDFs.

## Test 1 – Normal Text-Based Invoice

- **File:** `sample-invoice.pdf`
- **Extraction method:** Text extraction
- **Scenario:** Normal invoice containing vendor details, invoice number, dates, line items, subtotal, GST, and total.
- **Expected result:** Extract invoice details and pass the verification checks.
- **Actual result:** Vendor name, invoice number, dates, all six line items, subtotal, GST, and total were extracted correctly. The application displayed that the basic validation checks passed, and the verification check was recorded.
- **Status:** Passed.

## Test 2 – Scanned Invoice (OCR)

- **File:** `scanned_test_invoice.pdf`
- **Extraction method:** OCR using Tesseract.
- **Scenario:** Image-based scanned invoice.
- **Expected result:** Extract invoice details and line items from the scanned document.
- **Actual result:** OCR extracted the main invoice details, but some characters and numerical values were misread. Line items could not be extracted automatically. I checked the original invoice, manually entered all three line items, and verified the information. Verification checks passed after correction.
- **Status:** Passed after manual correction. OCR line-item extraction needs improvement.

## Test 3 – Incorrect Total Amount

- **File:** `test_invoice_3_total_mismatch.pdf`
- **Extraction method:** Text extraction
- **Scenario:** Invoice containing an intentionally incorrect total amount.
- **Expected result:** Detect the mismatch between subtotal plus GST and the stated total.
- **Actual result:** The application flagged the error: "Total Due does not match Subtotal + GST. Expected 1534.00." Recording was disabled while the error remained.
- **Status:** Passed – mismatch detected correctly.

## Test 4 – Missing Invoice Number

- **File:** `fictional_test_invoice_04.pdf`
- **Extraction method:** Text extraction
- **Scenario:** Invoice intentionally contains no invoice number.
- **Expected result:** Flag the missing invoice number and require human review.
- **Actual result:** The application displayed "Missing invoice number." Recording was disabled while the error remained. No invoice number was entered because it was intentionally missing from the test document.
- **Status:** Passed – missing information detected correctly.

## Test 5 – Incorrect GST Amount

- **File:** `fictional_test_invoice_05.pdf`
- **Extraction method:** Text extraction
- **Scenario:** Invoice states GST at 18%, but the GST amount is incorrect.
- **Expected result:** Detect the mismatch between the stated GST rate and GST amount.
- **Actual result:** The application displayed "GST amount does not match the stated rate. Expected approximately 360.00." Recording was disabled while the error remained.
- **Additional observation:** The printed total of ₹2,300 matched the subtotal plus the printed GST amount of ₹300. Therefore, the application did not flag a total mismatch.
- **Status:** Passed – GST mismatch detected correctly.

## Overall Testing Summary

- **Total test cases:** 5
- **Normal text-based invoice:** Details extracted correctly and verification check recorded.
- **Scanned invoice:** Main details extracted using OCR; line items required manual correction.
- **Incorrect total:** Detected correctly; recording disabled.
- **Missing invoice number:** Detected correctly; recording disabled.
- **Incorrect GST amount:** Detected correctly; recording disabled.

## Conclusion

The application successfully handled the five tested invoice scenarios and identified the intentional errors. Testing showed that scanned invoice line-item extraction needs improvement and may require manual correction.

The application performs basic invoice validation checks and supports human review. Recording is restricted when validation errors or warnings remain. It does not verify supplier authenticity, approve invoices, or make payments. All invoices require human review before any payment decision.
