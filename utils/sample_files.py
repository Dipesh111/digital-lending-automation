"""Small made-up PDF files to upload. Each kind differs, because the app refuses the same file twice."""


def pdf(kind: str) -> dict:
    return {
        "name": f"sample-{kind.lower()}.pdf",
        "mimeType": "application/pdf",
        "buffer": f"%PDF-1.4\n% Sample {kind}. Not a real document.\n%%EOF\n".encode(),
    }
