import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from .services.gemini_service import ask_gemini
from .services.drive_service import list_folders, list_files
from .video_links import VIDEO_LINKS


# ============================================================
# ACCUEIL
# ============================================================

@login_required
def home(request):
    """
    Page principale de la plateforme.
    Accessible uniquement aux utilisateurs connectés.
    """

    folders = list_folders() or []

    for folder in folders:
        folder["video_link"] = VIDEO_LINKS.get(
            folder.get("name")
        )

    return render(
        request,
        "courses/home.html",
        {
            "folders": folders,
        }
    )


# ============================================================
# DETAIL D'UN COURS
# ============================================================

@login_required
def course_detail(request, folder_id):
    """
    Affiche les fichiers d'un cours.
    """

    files = list_files(folder_id) or []

    folders = list_folders() or []

    folder_name = ""

    for folder in folders:

        if folder.get("id") == folder_id:

            folder_name = folder.get("name", "")

            break

    video_link = VIDEO_LINKS.get(folder_name)

    return render(
        request,
        "courses/course_detail.html",
        {
            "files": files,
            "video_link": video_link,
            "folder_name": folder_name,
        }
    )


# ============================================================
# CHATBOT
# ============================================================

@login_required
@require_POST
def chatbot_api(request):
    """
    API du chatbot.

    La requête doit être POST et l'utilisateur
    doit être authentifié.
    """

    try:

        data = json.loads(
            request.body.decode("utf-8")
        )

        query = data.get(
            "message",
            ""
        ).strip()

        if not query:

            return JsonResponse(
                {
                    "reply": "Veuillez poser une question."
                }
            )


        query_lower = query.lower()


        # ====================================================
        # SALUTATIONS
        # ====================================================

        greetings = {
            "bonjour",
            "bonsoir",
            "salut",
            "hello",
            "hi",
            "coucou",
        }

        if query_lower in greetings:

            return JsonResponse(
                {
                    "reply": (
                        "Bonjour 👋<br><br>"
                        "Je suis votre assistant pédagogique. "
                        "Je peux vous aider à rechercher vos cours, "
                        "vos documents ou à comprendre une notion."
                    )
                }
            )


        # ====================================================
        # RECHERCHE DES MATIERES
        # ====================================================

        folders = list_folders() or []


        synonyms = {
            "dl": "deep learning",
            "ml": "machine learning",
            "bdcc": "big data cloud computing",
            "ia": "intelligence artificielle",
        }


        expanded_query = query_lower

        words = query_lower.split()

        for key, value in synonyms.items():

            if key in words:

                expanded_query += " " + value


        # ====================================================
        # RECHERCHE D'UNE MATIERE
        # ====================================================

        for folder in folders:

            folder_name = folder.get(
                "name",
                ""
            ).strip()


            if not folder_name:
                continue


            folder_lower = folder_name.lower()


            folder_words = [
                word
                for word in folder_lower.split()
                if len(word) > 3
            ]


            match = (
                folder_lower in expanded_query
                or any(
                    word in expanded_query
                    for word in folder_words
                )
            )


            if match:

                video_url = VIDEO_LINKS.get(
                    folder_name
                )


                # ==========================================
                # DEMANDE DE VIDEO
                # ==========================================

                video_keywords = [
                    "video",
                    "vidéo",
                    "terabox",
                    "enregistrement",
                    "regarder",
                    "voir"
                ]


                wants_video = any(
                    word in query_lower
                    for word in video_keywords
                )


                if wants_video and video_url:

                    return JsonResponse(
                        {
                            "reply": (
                                f"📚 <strong>{folder_name}</strong><br><br>"
                                f"🎥 Vous pouvez regarder les "
                                f"enregistrements du cours ici :<br><br>"
                                f"<a href=\"{video_url}\" "
                                f"target=\"_blank\" "
                                f"rel=\"noopener noreferrer\">"
                                f"👉 Ouvrir les vidéos"
                                f"</a>"
                            )
                        }
                    )


                # ==========================================
                # MATIERE SANS VIDEO
                # ==========================================

                if not video_url:

                    return JsonResponse(
                        {
                            "reply": (
                                f"📚 Le cours "
                                f"<strong>{folder_name}</strong> "
                                f"est disponible sur la plateforme."
                            )
                        }
                    )


                # ==========================================
                # MATIERE + VIDEO
                # ==========================================

                return JsonResponse(
                    {
                        "reply": (
                            f"📚 <strong>{folder_name}</strong>"
                            f"<br><br>"
                            f"Le cours est disponible sur la "
                            f"plateforme.<br>"
                            f"🎥 <a href=\"{video_url}\" "
                            f"target=\"_blank\" "
                            f"rel=\"noopener noreferrer\">"
                            f"Voir les vidéos"
                            f"</a>"
                        )
                    }
                )


        # ====================================================
        # GEMINI
        # ====================================================

        answer = ask_gemini(query)


        return JsonResponse(
            {
                "reply": answer
            }
        )


    except json.JSONDecodeError:

        return JsonResponse(
            {
                "reply": "❌ Requête JSON invalide."
            },
            status=400
        )


    except Exception as e:

        print(
            "Erreur chatbot :",
            str(e)
        )

        return JsonResponse(
            {
                "reply": (
                    "❌ Une erreur est survenue "
                    "pendant le traitement de votre question."
                )
            },
            status=500
        )