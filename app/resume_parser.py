from pathlib import Path
import pymupdf
from docx import Document


def extract_text_from_file(file_path):
    file_path = Path(file_path)

    if file_path.suffix.lower() == ".txt":
        return file_path.read_text(encoding="utf-8")

    elif file_path.suffix.lower() == ".pdf":
        text = ""

        pdf = pymupdf.open(file_path)

        for page in pdf:
            text += page.get_text()

        pdf.close()

        return text

    elif file_path.suffix.lower() == ".docx":
        document = Document(file_path)

        return "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

    else:
        raise ValueError(
            f"Unsupported file type: {file_path.suffix}"
        )


def load_resumes(resume_folder):
    resume_folder = Path(resume_folder)

    resumes = []

    for file_path in resume_folder.iterdir():

        if (
            file_path.is_file()
            and file_path.suffix.lower()
            in [".txt", ".pdf", ".docx"]
        ):

            try:
                text = extract_text_from_file(file_path)

                resumes.append({
                    "filename": file_path.name,
                    "text": text
                })

            except Exception as error:
                print(
                    f"Could not read {file_path.name}: {error}"
                )

    return resumes