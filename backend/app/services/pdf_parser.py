
import pymupdf


def extract_pdf_text(pdf_bytes: bytes) -> str:
    if not pdf_bytes:
        raise ValueError("The uploaded file is empty")

    try:
        with pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        ) as document:
            if document.needs_pass:
                raise ValueError("Password-protected PDFs are not supported")

            pages = []

            for page in document:
                pages.append(page.get_text("text", sort=True))

            text = "\n".join(pages).strip()

    except ValueError:
        raise
    except Exception as error:
        raise ValueError("Unable to read the PDF file") from error

    if not text:
        raise ValueError(
            "No readable text found. Scanned PDFs require OCR."
        )

    return text
