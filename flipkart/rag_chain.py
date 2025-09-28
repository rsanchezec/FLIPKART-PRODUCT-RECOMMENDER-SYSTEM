from langchain_groq import ChatGroq  # Modelo de lenguaje de Groq (chat LLM) usado para generar y reescribir preguntas.
from langchain.chains import create_history_aware_retriever, create_retrieval_chain  # Utilidades para construir cadenas RAG con historial.
from langchain.chains.combine_documents import create_stuff_documents_chain  # Combina documentos recuperados en un prompt para el modelo.
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder  # Plantillas de prompts con soporte para historial de mensajes.
from langchain_core.runnables.history import RunnableWithMessageHistory  # Wrapper para ejecutar un chain manteniendo historial de conversación.
from langchain_community.chat_message_histories import ChatMessageHistory  # Implementación concreta para guardar historial de chats en memoria.
from langchain_core.chat_history import BaseChatMessageHistory  # Interfaz base para manejo de historial de conversación.
from flipkart.config import Config  # Configuración centralizada con parámetros (modelo, etc.).

class RAGChainBuilder:  # Clase para construir una cadena RAG (Retrieval-Augmented Generation) con historial de chat.
    def __init__(self, vector_store):
        self.vector_store = vector_store  # Guarda el vector store (donde están los embeddings).
        self.model = ChatGroq(model=Config.RAG_MODEL, temperature=0.5)  # Inicializa el modelo de Groq con temperatura controlada.
        self.history_store = {}  # Diccionario para almacenar historiales por sesión (clave: session_id).

    def _get_history(self, session_id: str) -> BaseChatMessageHistory:  # Método interno para obtener/crear historial de conversación.
        if session_id not in self.history_store:  # Si no existe historial para ese session_id...
            self.history_store[session_id] = ChatMessageHistory()  # ...crea uno nuevo en memoria.
        return self.history_store[session_id]  # Devuelve el historial asociado a la sesión.

    def build_chain(self):  # Construye toda la cadena RAG con historial.
        retriever = self.vector_store.as_retriever(search_kwargs={"k": 3})  
        # Crea un retriever desde el vector store, configurado para devolver los 3 documentos más relevantes.

        context_prompt = ChatPromptTemplate.from_messages([  # Prompt para reescribir preguntas considerando historial.
            ("system", "Dada la historia del chat y la pregunta del usuario, reescribe la pregunta para que sea independiente."),
            MessagesPlaceholder(variable_name="chat_history"),  # Inserta el historial de la conversación.
            ("human", "{input}")  # La nueva pregunta del usuario.
        ])

        qa_prompt = ChatPromptTemplate.from_messages([  # Prompt principal de preguntas y respuestas con contexto.
            ("system", """Eres un bot de comercio electrónico que responde preguntas sobre productos usando reseñas y títulos.
                          Limítate al contexto. Sé conciso y útil.\n\nCONTEXTO:\n{context}\n\nPREGUNTA: {input}"""),
            MessagesPlaceholder(variable_name="chat_history"),  # Inserta historial previo.
            ("human", "{input}")  # Pregunta actual del usuario.
        ])

        history_aware_retriever = create_history_aware_retriever(  
            self.model, retriever, context_prompt  
        )
        # Crea un retriever que reformula la pregunta usando el modelo y el historial antes de buscar en el vector store.

        question_answer_chain = create_stuff_documents_chain(  
            self.model, qa_prompt  
        )
        # Crea la cadena de preguntas y respuestas que usa los documentos recuperados + el prompt de QA.

        rag_chain = create_retrieval_chain(  
            history_aware_retriever, question_answer_chain  
        )
        # Une el retriever y la cadena de QA en un pipeline completo de RAG.

        return RunnableWithMessageHistory(  # Envuelve el RAG en un runnable con soporte de historial persistente.
            rag_chain,
            self._get_history,                   # Función para recuperar historial según session_id.
            input_messages_key="input",          # Clave usada para mensajes de entrada.
            history_messages_key="chat_history", # Clave usada para el historial de conversación.
            output_messages_key="answer"         # Clave para almacenar la salida del modelo.
        )
