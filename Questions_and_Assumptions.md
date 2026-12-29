# Questions and Assumptions

## Questions for the City Council

The challenge describes an invoice verification process but does not provide specific council policies. I would ask the following questions before using this tool in a real environment.

1. What invoice formats are commonly received from suppliers?
2. Are invoices received only in English, or are other languages used?
3. Are there specific GST rates or tax validation rules that should be followed?
4. Should invoice information be stored in a database for future reference?
5. Should the system check for duplicate invoices across previous submissions?
6. What additional information must be verified before an invoice can be approved?

## Assumptions Made

Since the challenge did not provide answers to these questions, I made the following assumptions:

1. **Invoice format:** The application accepts supplier invoices in PDF format, including scanned PDFs.
2. **Language:** Test invoices use English text.
3. **Extraction:** Text extraction is attempted first. OCR is used when the PDF does not contain readable text.
4. **Manual correction:** Users can review and correct extracted invoice details and line items.
5. **GST validation:** The application checks the GST amount against the GST rate stated on the invoice.
6. **Total validation:** The application checks whether the total amount matches the subtotal plus GST.
7. **Missing information:** Important missing fields, such as the invoice number, require human review.
8. **Recording checks:** A verification check can only be recorded when no validation errors or warnings remain. The application disables the recording option when unresolved issues are present.
9. **Duplicate detection:** Duplicate checking is limited to the current application session because persistent database storage is not implemented.
10. **Human approval:** The application only supports verification and does not approve invoices or initiate payments.
11. **OCR limitations:** OCR may misread information, especially in low-quality scans or complex invoice layouts. Users must verify extracted information before making decisions.

## Limitations

- Automatic line-item extraction may not work correctly for every scanned invoice.
- Extraction uses pattern matching and may need adjustments for different invoice layouts.
- Duplicate detection does not persist across application sessions.
- The application does not connect to a real payment or accounting system.
- All verification results require human review.
