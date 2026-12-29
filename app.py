import os
import shutil
import math
import streamlit as st
import pdfplumber
import pandas as pd
import pytesseract
import fitz
import re
import hashlib

from PIL import Image, ImageOps, ImageEnhance
from io import BytesIO
from decimal import Decimal, InvalidOperation


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Invoice Verification Tool",
    page_icon="📄",
    layout="wide"
)

st.title("Invoice Verification Tool")

st.write("### Upload and review supplier invoices")

st.write(
    "Upload a supplier invoice PDF and review the extracted details. "
    "Check the information before it is used for any payment decision."
)

# Use an environment setting or locate Tesseract automatically.
# The Windows path is retained as a fallback for your computer.

tesseract_path = (
    os.environ.get("TESSERACT_CMD")
    or shutil.which("tesseract")
    or r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

pytesseract.pytesseract.tesseract_cmd = tesseract_path

# New cache version ensures that old extraction results are not reused.
APP_VERSION = "v2"


# ==================================================
# 2. AMOUNT AND TEXT HELPERS
# ==================================================

def parse_amount(value):

    if value is None:
        return None

    if pd.isna(value):
        return None

    cleaned = str(value).strip()

    if not cleaned:
        return None

    cleaned = re.sub(r"[^0-9,.\-]", "", cleaned)
    cleaned = cleaned.replace(",", "")

    try:
        number = float(Decimal(cleaned))

        if not math.isfinite(number):
            return None

        return number

    except (InvalidOperation, ValueError, TypeError):
        return None


def finite_number(value):

    if value is None or pd.isna(value):
        return None

    try:
        number = float(value)

        if math.isfinite(number):
            return number

        return None

    except (ValueError, TypeError):
        return None


def find_value(pattern, text):

    match = re.search(
        pattern,
        text,
        re.IGNORECASE | re.MULTILINE
    )

    return match.group(1).strip() if match else ""


def extract_amount(pattern, text):

    match = re.search(
        pattern,
        text,
        re.IGNORECASE | re.MULTILINE
    )

    if not match:
        return None

    return parse_amount(match.group(1))


# ==================================================
# 3. NORMAL PDF TEXT EXTRACTION
# ==================================================

def extract_normal_pdf_text(pdf_bytes):

    page_texts = []

    try:

        with pdfplumber.open(BytesIO(pdf_bytes)) as pdf:

            for page in pdf.pages:

                text = page.extract_text() or ""
                page_texts.append(text)

    except Exception:
        return ""

    return "\n".join(page_texts).strip()


# ==================================================
# 4. IMAGE PREPROCESSING FOR OCR
# ==================================================

def preprocess_image(image):

    image = image.convert("RGB")

    width, height = image.size

    image = image.resize(
        (width * 2, height * 2),
        Image.Resampling.LANCZOS
    )

    image = ImageOps.grayscale(image)
    image = ImageOps.autocontrast(image)

    enhancer = ImageEnhance.Contrast(image)
    image = enhancer.enhance(1.5)

    return image


# ==================================================
# 5. OCR EXTRACTION
# ==================================================

def extract_ocr_text(pdf_bytes):

    extracted_pages = []

    try:

        document = fitz.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        for page_number, page in enumerate(document):

            st.info(
                f"Processing page {page_number + 1} using OCR..."
            )

            pix = page.get_pixmap(
                matrix=fitz.Matrix(3, 3),
                alpha=False
            )

            image = Image.open(
                BytesIO(pix.tobytes("png"))
            )

            image = preprocess_image(image)

            candidates = []

            for page_mode in [6, 4, 11]:

                config = f"--oem 3 --psm {page_mode}"

                text = pytesseract.image_to_string(
                    image,
                    config=config
                )

                score = (
                    len(text.strip())
                    + text.count("\n") * 15
                    + len(
                        re.findall(
                            r"invoice|subtotal|total|GST|date|amount",
                            text,
                            re.IGNORECASE
                        )
                    ) * 30
                )

                candidates.append((score, text))

            best_text = max(
                candidates,
                key=lambda item: item[0]
            )[1]

            extracted_pages.append(best_text)

        document.close()

    except Exception as error:

        st.error(f"OCR processing failed: {error}")
        return ""

    return "\n".join(extracted_pages).strip()


def extract_pdf_text(pdf_bytes):

    normal_text = extract_normal_pdf_text(pdf_bytes)

    if len(normal_text.strip()) >= 20:

        st.success("PDF text extracted successfully.")

        return normal_text, "Text extraction"

    st.warning(
        "No readable text was found. Trying OCR to read the scanned invoice..."
    )

    ocr_text = extract_ocr_text(pdf_bytes)

    if ocr_text.strip():

        st.success("Invoice text extracted successfully.")

        return ocr_text, "OCR"

    return "", "No text found"


# ==================================================
# 6. INVOICE FIELD EXTRACTION
# ==================================================

def extract_invoice_fields(text):

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    vendor = ""

    for line in lines[:10]:

        candidate = line

        # Remove fictional test headings.
        candidate = re.sub(
            r"^\s*FICTIONAL\s+TEST\s+INVOICE\s+\d+\s*",
            "",
            candidate,
            flags=re.IGNORECASE
        ).strip()

        # Remove the TAX INVOICE label and everything after it.
        # This preserves the supplier name before the label.
        candidate = re.sub(
            r"\bTAX\s+INVOICE\b.*$",
            "",
            candidate,
            flags=re.IGNORECASE
        ).strip()

        # Remove a fictional supplier label and text after it.
        candidate = re.split(
            r"\bFICTIONAL\s+SUPPLIER\b",
            candidate,
            maxsplit=1,
            flags=re.IGNORECASE
        )[0].strip()

        # Remove address information following a pipe.
        candidate = candidate.split("|")[0].strip()

        if not candidate:
            continue

        # Skip invoice labels and other non-vendor information.
        if re.search(
            r"invoice no|invoice number|invoice date|"
            r"due date|bill to|important:|description|"
            r"subtotal|total due",
            candidate,
            re.IGNORECASE
        ):
            continue

        # Avoid selecting generic fictional-company descriptions.
        if re.fullmatch(
            r"(?:a\s+)?fictional\s+company",
            candidate,
            re.IGNORECASE
        ):
            continue

        if re.search(r"[A-Za-z]", candidate):

            vendor = candidate
            break

    invoice_number = find_value(
        r"^\s*Invoice\s*(?:No\.?|Number)\s*[:#]?\s*"
        r"([A-Z0-9][A-Z0-9./-]*)",
        text
    )

    invoice_date = find_value(
        r"Invoice\s*Date\s*:?\s*([^\n]+)",
        text
    )

    due_date = find_value(
        r"Due\s*Date\s*:?\s*([^\n]+)",
        text
    )

    subtotal = extract_amount(
        r"Subtotal\s*:?\s*[^0-9\n]*"
        r"([0-9,]+\.\d{2})",
        text
    )

    gst_match = re.search(
        r"GST\s*(?:at|@)?\s*(\d+(?:\.\d+)?)\s*%\s*"
        r"[^0-9\n]*([0-9,]+\.\d{2})",
        text,
        re.IGNORECASE
    )

    gst_rate = None
    gst_amount = None

    if gst_match:

        gst_rate = parse_amount(gst_match.group(1))
        gst_amount = parse_amount(gst_match.group(2))

    total_due = extract_amount(
        r"Total\s*Due\s*:?\s*[^0-9\n]*"
        r"([0-9,]+\.\d{2})",
        text
    )

    return {
        "vendor": vendor,
        "invoice_number": invoice_number,
        "invoice_date": invoice_date,
        "due_date": due_date,
        "subtotal": subtotal,
        "gst_rate": gst_rate,
        "gst_amount": gst_amount,
        "total_due": total_due
    }


# ==================================================
# 7. LINE ITEM EXTRACTION
# ==================================================

def extract_line_items(text):

    items = []

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    row_pattern = re.compile(
        r"^\s*(?:\d+\s+)?"
        r"(.+?)\s+"
        r"(\d{1,4})\s+"
        r"[^0-9\n]*"
        r"([0-9,]+\.\d{2})\s+"
        r"[^0-9\n]*"
        r"([0-9,]+\.\d{2})\s*$"
    )

    for line in lines:

        if re.search(
            r"subtotal|GST|total due|invoice|"
            r"unit price|description|payment terms",
            line,
            re.IGNORECASE
        ):
            continue

        match = row_pattern.match(line)

        if not match:
            continue

        description = match.group(1).strip()

        if not re.search(r"[A-Za-z]", description):
            continue

        quantity = int(match.group(2))

        unit_price = parse_amount(match.group(3))
        amount = parse_amount(match.group(4))

        if unit_price is None or amount is None:
            continue

        items.append({
            "Description": description,
            "Qty": quantity,
            "Unit Price": unit_price,
            "Amount": amount
        })

    return items


# ==================================================
# 8. SESSION STATE
# ==================================================

if "invoice_data" not in st.session_state:
    st.session_state.invoice_data = {}

if "processed_invoices" not in st.session_state:
    st.session_state.processed_invoices = {}


# ==================================================
# 9. UPLOAD INVOICE
# ==================================================

uploaded_file = st.file_uploader(
    "Upload supplier invoice PDF",
    type=["pdf"]
)

if uploaded_file is not None:

    pdf_bytes = uploaded_file.getvalue()

    file_hash = hashlib.sha256(
        pdf_bytes
    ).hexdigest()

    # Versioned cache key forces extraction with the updated code.
    cache_key = f"{APP_VERSION}_{file_hash}"

    if cache_key not in st.session_state.invoice_data:

        with st.spinner("Reading invoice..."):

            extracted_text, extraction_method = extract_pdf_text(
                pdf_bytes
            )

            if extracted_text:

                fields = extract_invoice_fields(
                    extracted_text
                )

                line_items = extract_line_items(
                    extracted_text
                )

                st.session_state.invoice_data[cache_key] = {
                    "text": extracted_text,
                    "method": extraction_method,
                    "fields": fields,
                    "items": line_items
                }

            else:

                st.error(
                    "No readable invoice text could be extracted. "
                    "Please try another PDF."
                )

    # ==================================================
    # 10. REVIEW EXTRACTED INFORMATION
    # ==================================================

    if cache_key in st.session_state.invoice_data:

        data = st.session_state.invoice_data[cache_key]

        fields = data["fields"]

        st.divider()

        st.subheader("Review and Edit Invoice Details")

        st.caption(
            f"Extraction method: {data['method']}. "
            "Check every field, especially values read from scanned documents."
        )

        col1, col2 = st.columns(2)

        with col1:

            vendor = st.text_input(
                "Vendor Name",
                value=fields["vendor"],
                key=f"vendor_{cache_key}"
            )

            invoice_number = st.text_input(
                "Invoice Number",
                value=fields["invoice_number"],
                key=f"number_{cache_key}"
            )

            invoice_date = st.text_input(
                "Invoice Date",
                value=fields["invoice_date"],
                key=f"date_{cache_key}"
            )

        with col2:

            due_date = st.text_input(
                "Due Date",
                value=fields["due_date"],
                key=f"due_{cache_key}"
            )

            subtotal_input = st.text_input(
                "Subtotal",
                value=(
                    str(fields["subtotal"])
                    if fields["subtotal"] is not None
                    else ""
                ),
                key=f"subtotal_{cache_key}"
            )

            gst_rate_input = st.text_input(
                "GST Rate (%)",
                value=(
                    str(fields["gst_rate"])
                    if fields["gst_rate"] is not None
                    else ""
                ),
                key=f"rate_{cache_key}"
            )

        col3, col4 = st.columns(2)

        with col3:

            gst_input = st.text_input(
                "GST Amount",
                value=(
                    str(fields["gst_amount"])
                    if fields["gst_amount"] is not None
                    else ""
                ),
                key=f"gst_{cache_key}"
            )

        with col4:

            total_input = st.text_input(
                "Total Due",
                value=(
                    str(fields["total_due"])
                    if fields["total_due"] is not None
                    else ""
                ),
                key=f"total_{cache_key}"
            )

        # ==================================================
        # 11. LINE ITEM REVIEW
        # ==================================================

        st.divider()

        st.subheader("Line Items")

        st.write(
            "Review the extracted line items. You can edit "
            "existing rows or add missing items."
        )

        default_items = data["items"]

        if not default_items:

            st.warning(
                "Line items could not be extracted automatically. "
                "You can enter them manually."
            )

            default_items = [{
                "Description": "",
                "Qty": 0,
                "Unit Price": 0.0,
                "Amount": 0.0
            }]

        elif data["method"] == "OCR":

            st.warning(
                "OCR may misread quantities and prices. "
                "Check every line item against the original scanned invoice."
            )

        items_df = pd.DataFrame(default_items)

        edited_items = st.data_editor(
            items_df,
            num_rows="dynamic",
            use_container_width=True,
            key=f"items_{cache_key}",
            column_config={
                "Description": st.column_config.TextColumn(
                    "Description"
                ),
                "Qty": st.column_config.NumberColumn(
                    "Qty",
                    min_value=0,
                    step=1
                ),
                "Unit Price": st.column_config.NumberColumn(
                    "Unit Price",
                    min_value=0.0,
                    format="%.2f"
                ),
                "Amount": st.column_config.NumberColumn(
                    "Amount",
                    min_value=0.0,
                    format="%.2f"
                )
            }
        )

        # ==================================================
        # 12. VERIFICATION
        # ==================================================

        st.divider()

        st.subheader("Verification Results")

        errors = []
        warnings = []

        subtotal = parse_amount(subtotal_input)
        gst_rate = parse_amount(gst_rate_input)
        gst_amount = parse_amount(gst_input)
        total_due = parse_amount(total_input)

        # Required field validation

        if not vendor.strip():
            errors.append("Missing vendor name.")

        if not invoice_number.strip():
            errors.append("Missing invoice number.")

        if not invoice_date.strip():
            errors.append("Missing invoice date.")

        if not due_date.strip():
            warnings.append("Missing due date. Please review.")

        if subtotal is None:
            errors.append("Missing or invalid Subtotal.")

        if gst_amount is None:
            errors.append("Missing or invalid GST amount.")

        if total_due is None:
            errors.append("Missing or invalid Total Due.")

        if gst_rate is None:
            warnings.append(
                "GST rate could not be identified. Please review it."
            )

        # Duplicate invoice validation

        invoice_key = (
            vendor.strip().lower()
            + "|"
            + invoice_number.strip().lower()
        )

        previous_file = None

        if vendor.strip() and invoice_number.strip():

            previous_file = st.session_state.processed_invoices.get(
                invoice_key
            )

        if (
            previous_file is not None
            and previous_file != file_hash
        ):

            errors.append(
                "Possible duplicate invoice detected in this session."
            )

        # GST validation

        if subtotal is not None and gst_rate is not None:

            expected_gst = round(
                subtotal * gst_rate / 100,
                2
            )

            if gst_amount is not None:

                if abs(expected_gst - gst_amount) > 0.02:

                    errors.append(
                        f"GST amount does not match the stated rate. "
                        f"Expected approximately {expected_gst:.2f}."
                    )

        # Total validation

        if (
            subtotal is not None
            and gst_amount is not None
            and total_due is not None
        ):

            expected_total = round(
                subtotal + gst_amount,
                2
            )

            if abs(expected_total - total_due) > 0.02:

                errors.append(
                    f"Total Due does not match Subtotal + GST. "
                    f"Expected {expected_total:.2f}."
                )

        # Line item validation

        valid_item_count = 0
        line_items_valid = True
        line_items_total = 0.0

        for index, row in edited_items.iterrows():

            description_value = row.get("Description", "")

            if pd.isna(description_value):
                description = ""
            else:
                description = str(description_value).strip()

            raw_quantity = row.get("Qty")
            raw_unit_price = row.get("Unit Price")
            raw_amount = row.get("Amount")

            quantity = finite_number(raw_quantity)
            unit_price = finite_number(raw_unit_price)
            amount = finite_number(raw_amount)

            # Ignore a completely empty/default blank row.
            if not description:

                values = [
                    raw_quantity,
                    raw_unit_price,
                    raw_amount
                ]

                has_entered_value = False

                for value in values:

                    if value is None or pd.isna(value):
                        continue

                    try:

                        numeric_value = float(value)

                        if not math.isfinite(numeric_value):
                            has_entered_value = True
                            break

                        if numeric_value != 0:
                            has_entered_value = True
                            break

                    except (ValueError, TypeError):

                        if str(value).strip():
                            has_entered_value = True
                            break

                if has_entered_value:

                    errors.append(
                        f"Line item {index + 1}: Description is missing."
                    )

                    line_items_valid = False

                continue

            valid_item_count += 1

            if (
                quantity is None
                or unit_price is None
                or amount is None
            ):

                errors.append(
                    f"Line item {index + 1}: "
                    "Quantity, Unit Price and Amount must contain valid numbers."
                )

                line_items_valid = False
                continue

            if quantity <= 0:

                errors.append(
                    f"Line item {index + 1}: "
                    "Quantity must be greater than zero."
                )

                line_items_valid = False

            if unit_price < 0 or amount < 0:

                errors.append(
                    f"Line item {index + 1}: "
                    "Unit Price and Amount cannot be negative."
                )

                line_items_valid = False

            calculated_amount = round(
                quantity * unit_price,
                2
            )

            if abs(calculated_amount - amount) > 0.02:

                errors.append(
                    f"Line item {index + 1}: "
                    "Quantity × Unit Price does not match Amount."
                )

                line_items_valid = False

            line_items_total += amount

        if valid_item_count == 0:

            warnings.append(
                "No line items were entered. Human review is required."
            )

        elif subtotal is not None and line_items_valid:

            line_items_total = round(line_items_total, 2)

            if abs(line_items_total - subtotal) > 0.02:

                errors.append(
                    f"Line items do not add up to Subtotal. "
                    f"Line item total: {line_items_total:.2f}."
                )

        # ==================================================
        # 13. DISPLAY RESULTS
        # ==================================================

        if errors:

            st.error("Needs human review.")

            for error in errors:
                st.write(f"❌ {error}")

        elif warnings:

            st.warning("Needs human review.")

            for warning in warnings:
                st.write(f"⚠️ {warning}")

        else:

            st.success(
                "Checks passed — ready for human review."
            )

            st.info(
                "The basic validation checks passed. "
                "A human clerk must still review the invoice."
            )

        # ==================================================
        # 14. RECORD VERIFICATION
        # ==================================================

        can_record = not errors and not warnings

        if not can_record:

            st.caption(
                "Recording is disabled while errors or warnings remain. "
                "Correct the issues and review the invoice before recording."
            )

        if st.button(
            "Record Verification Check",
            key=f"verify_{cache_key}",
            disabled=not can_record
        ):

            previous_file = st.session_state.processed_invoices.get(
                invoice_key
            )

            if previous_file == file_hash:

                st.info(
                    "This invoice has already been recorded in this session."
                )

            elif previous_file is not None:

                st.error(
                    "A possible duplicate invoice is already recorded."
                )

            else:

                st.session_state.processed_invoices[
                    invoice_key
                ] = file_hash

                st.success(
                    "Verification check recorded for this session."
                )

        # ==================================================
        # 15. SAFETY MESSAGE AND EXTRACTED TEXT
        # ==================================================

        st.divider()

        st.info(
            "This tool does not approve or pay invoices. "
            "A human clerk must review and approve them."
        )

        with st.expander("View complete extracted PDF text"):

            st.text(data["text"])
