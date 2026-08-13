from courses.services.drive_service import list_folders, list_files

folders = list_folders()

for folder in folders:

    print("\n" + "=" * 60)
    print("DOSSIER :", folder["name"])

    files = list_files(folder["id"])

    for file in files:
        print(f"- {file['name']} ({file['mimeType']})")