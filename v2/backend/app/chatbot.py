import json
import os
import uuid
from typing import Annotated, TypedDict
import operator
from langchain_google_genai import ChatGoogleGenerativeAI
import pymupdf

from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_core.tools import tool
from langchain_core.documents import Document
from langchain_chroma import Chroma
from langgraph.graph import StateGraph, END
from langchain_ollama.embeddings import OllamaEmbeddings
from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field

# ============================================
# EMBEDDING MODEL + CHROMA CONFIG
# ============================================
embedding_model = OllamaEmbeddings(model="embeddinggemma:300m")
CHROMA_BASE_DIR = os.path.join(os.path.dirname(__file__), "chroma_db")

# ============================================
# SESSIONS
# ============================================
_sessions = {}
_current_vector_store = None


def get_session(session_id):
    if session_id not in _sessions:
        _sessions[session_id] = {
            "vector_store": None,
            "chat_history": [],
        }
    return _sessions[session_id]


def reset_session(session_id):
    if session_id in _sessions:
        del _sessions[session_id]
    # Supprimer le ChromaDB sur disque
    persist_dir = os.path.join(CHROMA_BASE_DIR, session_id)
    if os.path.exists(persist_dir):
        import shutil
        shutil.rmtree(persist_dir)


# ============================================
# CHROMA VECTOR STORE
# ============================================
def get_vectorstore(session_id):
    """Récupère le vector store ChromaDB pour une session."""
    persist_dir = os.path.join(CHROMA_BASE_DIR, session_id)
    return Chroma(
        persist_directory=persist_dir,
        embedding_function=embedding_model,
        collection_name=session_id,
        collection_metadata={"hnsw:space": "cosine"},
    )


def chroma_has_documents(session_id):
    """Vérifie si ChromaDB a déjà des documents pour cette session."""
    persist_dir = os.path.join(CHROMA_BASE_DIR, session_id)
    if not os.path.exists(persist_dir):
        return False
    try:
        vs = get_vectorstore(session_id)
        return vs._collection.count() > 0
    except Exception:
        return False


def print_chroma_db(session_id, limit=None):
    """Affiche le contenu complet de ChromaDB pour debug."""
    try:
        vs = get_vectorstore(session_id)
        collection = vs._collection
        count = collection.count()

        print("=" * 60)
        print(f"CHROMADB SESSION: {session_id}")
        print(f"Total Documents: {count}")
        print("=" * 60)

        if count == 0:
            print("  (vide)")
            return

        results = collection.get(
            include=["metadatas", "documents"]
        )

        for i in range(len(results["ids"])):
            print(f"\n  Document {i+1}:")
            print(f"    ID:       {results['ids'][i]}")
            print(f"    Metadata: {results['metadatas'][i]}")
            print(f"    Contenu:  {results['documents'][i]}")
            print("-" * 40)

    except Exception as e:
        print(f"Erreur print_chroma_db: {e}")



# ============================================
# INGESTION
# ============================================
def ingest_course(course_text, session_id="default"):
    print("=" * 60)
    print("INGESTION DU COURS")

    # Vérifier si déjà indexé dans ChromaDB
    if chroma_has_documents(session_id):
        vs = get_vectorstore(session_id)
        count = vs._collection.count()
        print(f"Cours déjà indexé dans ChromaDB! ({count} documents)")
        print("=" * 60)
        return vs

    # Sinon, indexer
    documents = []

    if course_text.strip().lower().endswith(".pdf"):
        pdf_path = course_text.strip()
        print(f"Mode PDF: {pdf_path}")

        doc = pymupdf.open(pdf_path)
        print(f"Nombre de pages: {len(doc)}")

        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text().strip()

            if len(text) > 3:
                documents.append(Document(
                    page_content=text,
                    metadata={"source": pdf_path, "page": page_num + 1}
                ))
                print(f"  [Page {page_num + 1}] ({len(text)} cars)")
            else:
                print(f"  [Page {page_num + 1}] Ignoree ({len(text)} cars)")

        doc.close()

    else:
        print(f"Mode texte: {len(course_text)} caracteres")

        chunk_size = 500
        chunks = []
        lines = course_text.split("\n")
        current_chunk = ""

        for line in lines:
            if len(current_chunk) + len(line) > chunk_size and current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = line
            else:
                current_chunk += "\n" + line

        if current_chunk.strip():
            chunks.append(current_chunk.strip())

        chunks = [c for c in chunks if len(c) > 50]

        print(f"Nombre de chunks: {len(chunks)}")
        for i, c in enumerate(chunks[:10]):
            print(f"  [{i+1}] ({len(c)} cars) {c[:80]}...")

        for i, chunk in enumerate(chunks):
            documents.append(Document(
                page_content=chunk,
                metadata={"source": f"chunk_{i+1}"}
            ))

    # Sauvegarder dans ChromaDB
    persist_dir = os.path.join(CHROMA_BASE_DIR, session_id)
    vector_store = Chroma.from_documents(
        documents=documents,
        embedding=embedding_model,
        persist_directory=persist_dir,
        collection_name=session_id,
        collection_metadata={"hnsw:space": "cosine"},
    )

    print(f"Cours indexe et sauvegarde! ({len(documents)} documents)")
    print_chroma_db(session_id, limit=5)
    print("=" * 60)
    return vector_store


# ============================================
# TOOL
# ============================================
class SearchInCourseInput(BaseModel):
    query: str = Field(..., description="The query to search for in the course")


@tool(args_schema=SearchInCourseInput)
def search_in_course(query: str) -> str:
    """Search for relevant information in the course content."""
    global _current_vector_store

    print(f"\n🔍 search_in_course")
    print(f"🔎 query: {query}")

    if _current_vector_store is None:
        return "No course loaded."

    results = _current_vector_store.similarity_search_with_score(query, k=3)

    # Filtrer : garder seulement les résultats avec un bon score
    # (score bas = plus similaire pour cosine distance)
    SCORE_THRESHOLD = 0.7
    filtered = [(doc, score) for doc, score in results if score < SCORE_THRESHOLD]

    print(f"📊 {len(results)} résultats, {len(filtered)} pertinents (seuil: {SCORE_THRESHOLD})")
    for doc, score in results:
        status = "✅" if score < SCORE_THRESHOLD else "❌"
        print(f"   {status} score={score:.4f} | {doc.page_content[:80]}")

    if not filtered:
        return "Aucun contenu pertinent trouvé dans le cours pour cette question."

    output = ""
    for i, (doc, score) in enumerate(filtered):
        output += f"[Passage {i+1}] (score: {score:.4f}): {doc.page_content}\n\n"

    return output



TOOLS = {search_in_course.name: search_in_course}

# ============================================
# SYSTEM PROMPT
# ============================================
SYSTEM_PROMPT = """
Tu es "Study With Me", un assistant d'etude universitaire specialise dans l'aide aux etudiants.

# Tes capacites
1. RESUMER : Resumer tout le cours ou une partie specifique de maniere claire et structuree
2. EXPLIQUER : Expliquer un concept simplement avec des exemples concrets
3. EXERCICES : Generer des exercices (TD) varies sur tout le cours ou une partie
4. EXAMENS : Generer un examen complet avec bareme, duree et consignes
5. QUESTIONS : Repondre aux questions de l'etudiant sur le cours

# Regles strictes
- Reponds TOUJOURS en francais
- Base-toi UNIQUEMENT sur le contenu fourni du cours
- Si le contenu n'est pas dans le cours, dis-le clairement et poliment
- Ne JAMAIS inventer des informations qui ne sont pas dans le cours
- Si le message de l'utilisateur est "__LOAD_COURSE__" ou mentionne le chargement d'un cours, reponds par un message de bienvenue en confirmant que le cours est bien charge et invite l'etudiant a poser des questions

# Format de reponse
- Utilise le format Markdown pour structurer tes reponses
- Utilise des titres (##, ###) pour organiser les sections
- Utilise des listes a puces pour les enumerations
- Utilise **gras** pour les termes importants
- Pour les exercices : numerate les questions et indique la difficulte
- Pour les examens : inclus un en-tete (matiere, duree, bareme) + exercices avec points

# Style pedagogique
- Sois clair, structure et encourage l'etudiant
- Commence par une introduction courte avant de repondre en detail
- Termine par une synthese ou un conseil d'etude quand c'est pertinent
"""

# ============================================
# AGENT LANGGRAPH
# ============================================
class AgentState(TypedDict):
    messages: Annotated[list, operator.add]


def build_agent():
    # llm = ChatOllama(model="qwen3:8b", temperature=0)
    llm = ChatGoogleGenerativeAI(
            # model="gemini-1.5-pro",
            model="gemini-3-flash-preview",
            # model="gemini-2.0-flash",
            temperature=0,
            max_tokens=None,
            timeout=None,
            max_retries=2,
            # other params...
    )


    def search_node(state: AgentState):
        """Toujours chercher dans le cours avant de repondre."""
        user_query = ""
        for msg in reversed(state["messages"]):
            if isinstance(msg, HumanMessage):
                user_query = msg.content
                break

        # Ne pas chercher pour ces cas
        skip = not user_query or user_query == "__LOAD_COURSE__"
        if skip:
            return {"messages": []}

        try:
            result = search_in_course.invoke({"query": user_query})
        except Exception as e:
            result = f"Erreur lors de la recherche: {str(e)}"

        context_msg = SystemMessage(
            content=f"Voici le contenu pertinent trouve dans le cours :\n\n{result}\n\nUtilise UNIQUEMENT ce contenu pour repondre."
        )
        return {"messages": [context_msg]}


    def llm_node(state: AgentState):
        resp = llm.invoke(state["messages"])
        return {"messages": [resp]}

    g = StateGraph(AgentState)
    g.add_node("SEARCH", search_node)
    g.add_node("LLM", llm_node)
    g.add_edge("SEARCH", "LLM")
    g.add_edge("LLM", END)
    g.set_entry_point("SEARCH")

    return g.compile()


# ============================================
# FONCTION PRINCIPALE
# ============================================
def student_chatbot(user_message, course, session_id="default"):
    global _current_vector_store

    print("\n" + "=" * 60)
    print("NOUVELLE QUESTION")
    print(f"  User: {user_message}")
    print(f"  Session: {session_id}")

    session = get_session(session_id)

    if session["vector_store"] is None and course:
        session["vector_store"] = ingest_course(course, session_id)

    _current_vector_store = session["vector_store"]

    agent = build_agent()

    messages = [SystemMessage(content=SYSTEM_PROMPT)]
    messages += session["chat_history"]
    messages.append(HumanMessage(content=user_message))
    print(f"  Historique: {len(session['chat_history'])} messages")

    print("  Appel de l'agent...")
    result = agent.invoke({"messages": messages})

    reply = result["messages"][-1].content
    if isinstance(reply, list):
        reply = reply[0]["text"]

    print(f"\n  Reponse: {reply[:200]}")
    print("=" * 60)

    session["chat_history"].append(HumanMessage(content=user_message))
    session["chat_history"].append(AIMessage(content=reply))

    return reply
