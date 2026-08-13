from courses.knowledge import COURSES


def search_course(question):

    question = question.lower()

    for keyword, course in COURSES.items():

        if keyword in question:

            if "vidéo" in question or "video" in question:

                return (
                    f"🎥 Les vidéos de **{course['name']}** sont disponibles.\n\n"
                    f"{course['video']}"
                )

            if "pdf" in question or "document" in question or "cours" in question:

                return (
                    f"📄 Les documents de **{course['name']}** sont disponibles sur la plateforme."
                )

            return (
                f"📚 {course['name']}\n\n"
                f"📄 Documents disponibles\n"
                f"🎥 {course['video']}"
            )

    return None