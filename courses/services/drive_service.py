from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

import io
import os


SCOPES = [
    "https://www.googleapis.com/auth/drive.readonly"
]

SERVICE_ACCOUNT_FILE = "credentials.json"

FOLDER_ID = "1voMDZNWcsScBDa_Gbbf5U3V_SGJjlbo1"


# Cache du service Google Drive
_drive_service = None


def get_drive_service():
    """
    Création du service Google Drive.
    Le service est créé une seule fois.
    """

    global _drive_service

    if _drive_service is None:

        credentials = service_account.Credentials.from_service_account_file(
            SERVICE_ACCOUNT_FILE,
            scopes=SCOPES
        )

        _drive_service = build(
            "drive",
            "v3",
            credentials=credentials
        )

    return _drive_service



def list_folders():
    """
    Retourne les dossiers principaux des cours.
    """

    service = get_drive_service()

    results = service.files().list(
        q=(
            f"'{FOLDER_ID}' in parents "
            "and mimeType='application/vnd.google-apps.folder' "
            "and trashed=false"
        ),
        fields="files(id,name)",
        pageSize=1000
    ).execute()


    return results.get("files", [])




def list_files(folder_id):
    """
    Retourne les fichiers présents dans un dossier.
    Gère les raccourcis Google Drive.
    """

    service = get_drive_service()


    results = service.files().list(
        q=(
            f"'{folder_id}' in parents "
            "and trashed=false"
        ),
        fields=(
            "files("
            "id,"
            "name,"
            "mimeType,"
            "size,"
            "modifiedTime,"
            "shortcutDetails,"
            "webViewLink,"
            "webContentLink"
            ")"
        ),
        pageSize=1000
    ).execute()



    files = []


    for file in results.get("files", []):


        # Cas d'un raccourci Google Drive
        if file.get("mimeType") == "application/vnd.google-apps.shortcut":

            try:

                target_id = file["shortcutDetails"]["targetId"]


                target = service.files().get(
                    fileId=target_id,
                    fields=(
                        "id,"
                        "name,"
                        "mimeType,"
                        "size,"
                        "modifiedTime,"
                        "webViewLink,"
                        "webContentLink"
                    )
                ).execute()


                files.append(target)


            except Exception as e:

                print(
                    "Erreur récupération raccourci :",
                    e
                )


        else:

            files.append(file)



    return files




def get_file(file_id):
    """
    Récupère les informations d'un fichier précis.
    """

    service = get_drive_service()


    file = service.files().get(
        fileId=file_id,
        fields=(
            "id,"
            "name,"
            "mimeType,"
            "size,"
            "modifiedTime,"
            "webViewLink,"
            "webContentLink"
        )
    ).execute()


    return file





def download_file(file_id, output_path):
    """
    Télécharge un fichier Google Drive localement.
    """

    service = get_drive_service()


    request = service.files().get_media(
        fileId=file_id
    )


    directory = os.path.dirname(output_path)


    if directory:
        os.makedirs(
            directory,
            exist_ok=True
        )



    file_handle = io.FileIO(
        output_path,
        "wb"
    )


    downloader = MediaIoBaseDownload(
        file_handle,
        request
    )


    done = False


    try:

        while not done:

            status, done = downloader.next_chunk()


            if status:

                print(
                    f"Téléchargement : {int(status.progress()*100)}%"
                )


    finally:

        file_handle.close()



    return output_path




def search_files(name):
    """
    Recherche un fichier par nom dans Google Drive.
    """

    service = get_drive_service()


    results = service.files().list(
        q=(
            f"name contains '{name}' "
            "and trashed=false"
        ),
        fields="files(id,name,mimeType)",
        pageSize=100
    ).execute()


    return results.get("files", [])