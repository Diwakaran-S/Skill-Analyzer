import fitz


def extract_text_from_pdf(uploaded_file):
    """
    Extract text from every page of a PDF resume.
    """

    try:
        pdf_bytes = uploaded_file.getvalue()

        document = fitz.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        pages = []

        for page_number, page in enumerate(document):

            page_text = page.get_text("text")

            if page_text:
                pages.append(
                    f"\n--- Page {page_number + 1} ---\n"
                    f"{page_text}"
                )

        document.close()

        full_text = "\n".join(pages)

        return full_text.strip()

    except Exception as e:

        raise Exception(
            f"Unable to read PDF: {str(e)}"
        )