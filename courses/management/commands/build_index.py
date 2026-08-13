import os

from django.core.management.base import BaseCommand

from courses.services.drive_service import (
    list_folders,
    list_files,
    download_file
)

from courses.services.pdf_service import (
    extract_text_from_pdf,
    split_text
)

from courses.services.embedding_service import add_chunks


class Command(BaseCommand):

    help = "Construit l'index vectoriel depuis Google Drive"


    def handle(self, *args, **kwargs):

        pdf_folder = "media/pdfs"

        os.makedirs(
            pdf_folder,
            exist_ok=True
        )


        total = 0


        folders = list_folders()


        for folder in folders:

            self.stdout.write(
                f"📚 Matière : {folder['name']}"
            )


            files = list_files(
                folder["id"]
            )


            for file in files:


                if not file["name"].lower().endswith(".pdf"):
                    continue


                filename = file["name"]

                pdf_path = os.path.join(
                    pdf_folder,
                    filename
                )


                self.stdout.write(
                    f"⬇️ Téléchargement : {filename}"
                )


                download_file(
                    file["id"],
                    pdf_path
                )


                self.stdout.write(
                    f"📖 Extraction : {filename}"
                )


                text = extract_text_from_pdf(
                    pdf_path
                )


                chunks = split_text(
                    text
                )


                add_chunks(
                    chunks,
                    filename
                )


                total += len(chunks)



        self.stdout.write(
            self.style.SUCCESS(
                f"✅ Index construit avec {total} morceaux."
            )
        )