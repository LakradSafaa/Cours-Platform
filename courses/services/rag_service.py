from .embedding_service import search
from .gemini_service import ask_gemini


def ask_rag(question):

    passages = search(question)

    if not passages:
        prompt = f"""
Tu es un assistant pédagogique.

Tu aides les étudiants du Master BDCC.

Réponds en français.

Question :

{question}
"""
        return ask_gemini(prompt)

    context = "\n\n".join(passages)

    prompt = f"""
Tu es un assistant pédagogique du Master BDCC.

Réponds uniquement à partir du contexte suivant.

Si le contexte ne contient pas la réponse, indique-le clairement puis complète avec tes connaissances si nécessaire.

================ CONTEXTE ================

{context}

==========================================

Question :

{question}
"""

    return ask_gemini(prompt)