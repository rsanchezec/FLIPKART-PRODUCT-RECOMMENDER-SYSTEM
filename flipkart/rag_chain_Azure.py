from langchain_openai import AzureChatOpenAI  # Importa el LLM de Azure OpenAI para chats.
from langchain.chains import create_history_aware_retriever, create_retrieval_chain  # Funciones para armar cadenas RAG y retrievers conscientes del historial.
from langchain.chains.combine_documents import create_stuff_documents_chain  # Crea una cadena que “inyecta” documentos en el prompt (stuff).
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder  # Utilidades para construir prompts con placeholders (incluye historial).
from langchain_core.runnables.history import RunnableWithMessageHistory  # Wrapper que añade persistencia de historial a una cadena.
from langchain_community.chat_message_histories import ChatMessageHistory  # Implementación in-memory del historial de mensajes.
from langchain_core.chat_history import BaseChatMessageHistory  # Interfaz base para historiales (typing).
from flipkart.config import Config  # Carga variables de configuración (endpoints, claves, deployment, etc.).


class RAGChainBuilder:
    def __init__(self, vector_store):
        self.vector_store = vector_store  # Guarda la referencia al vector store (fuente de recuperación de contexto).

        # Inicializa el modelo de Azure OpenAI con credenciales/ajustes definidos en config.py.
        # temperature=0.5: balance entre creatividad y precisión (0 = determinista, 1 = más creativo).
        self.model = AzureChatOpenAI(
            azure_endpoint=Config.AZURE_OPENAI_ENDPOINT,                # URL base de tu recurso Azure OpenAI
            api_key=Config.AZURE_OPENAI_API_KEY,                        # Clave del recurso
            api_version="2024-05-01-preview",                           # Versión de la API
            azure_deployment=Config.AZURE_OPENAI_DEPLOYMENT_NAME,       # Nombre del deployment (ej. "rsc-gpt-4o")
            temperature=0.3                                             # 0 = respuestas más determinísticas
        )


        self.history_store = {}  # Diccionario {session_id: ChatMessageHistory()} para mantener conversaciones separadas por sesión.

    def _get_history(self, session_id: str) -> BaseChatMessageHistory:
        # Si no existe historial para la sesión dada, crea uno nuevo en memoria.
        if session_id not in self.history_store:
            self.history_store[session_id] = ChatMessageHistory()
        # Devuelve el historial asociado a ese session_id.
        return self.history_store[session_id]
    
    def build_chain(self):
        # Crea un retriever a partir del vector store; devolverá los 5 documentos más relevantes por consulta.
        retriever = self.vector_store.as_retriever(search_kwargs={"k": 3})

        # Prompt para reescritura de pregunta: usa historial + entrada del usuario para formular una
        # pregunta independiente (útil en diálogos multilínea).
        context_prompt = ChatPromptTemplate.from_messages([
            ("system", "Dado el historial del chat y la pregunta del usuario, reescribe la pregunta para que sea independiente. Responde en español."),
            MessagesPlaceholder(variable_name="chat_history"),  # Aquí se insertará la lista de mensajes previos.
            ("human", "{input}")  # Placeholder de la entrada actual del usuario.
        ])

        # Prompt principal de QA: instruye al modelo a responder usando SOLO el contexto recuperado
        # (reseñas y títulos), manteniéndose conciso y útil.
        qa_prompt = ChatPromptTemplate.from_messages([
            ("system", """Eres un bot de comercio electrónico que responde preguntas sobre productos usando reseñas y títulos.
                Analiza las reseñas y haz inferencias razonables basándote en las características mencionadas.
                Limítate al contexto pero interpreta la información disponible para dar respuestas útiles.

                CONTEXTO:
                {context}

                PREGUNTA: {input}""")
            , MessagesPlaceholder(variable_name="chat_history"), ("human", "{input}")
        ])

        # Crea un retriever “consciente del historial”: antes de buscar, el modelo reescribe la pregunta
        # con base en el historial y así mejora la recuperación en diálogos.
        history_aware_retriever = create_history_aware_retriever(
            self.model,   # LLM que reescribe la pregunta.
            retriever,    # Retriever base (consulta al vector store).
            context_prompt  # Prompt que guía la reescritura.
        )

        # Crea la cadena de respuesta que “empaqueta” (stuff) los documentos recuperados en el prompt de QA
        # y los pasa al LLM para generar la respuesta final.
        question_answer_chain = create_stuff_documents_chain(
            self.model,   # LLM que generará la respuesta.
            qa_prompt     # Prompt que define el estilo y restricciones de la respuesta.
        )

        # Conecta el retriever consciente del historial con la cadena de QA para formar un pipeline RAG completo.
        rag_chain = create_retrieval_chain(
            history_aware_retriever,  # Paso 1: reescritura + recuperación de docs relevantes.
            question_answer_chain     # Paso 2: generación de respuesta usando esos docs como contexto.
        )

        # Envuelve el RAG en un runnable con soporte de historial:
        # - input_messages_key: clave esperada para la entrada del usuario.
        # - history_messages_key: dónde se inyecta/lee el historial.
        # - output_messages_key: dónde se guardará la salida generada.
        return RunnableWithMessageHistory(
            rag_chain,
            self._get_history,             # Callback para obtener el historial a partir de un session_id.
            input_messages_key="input",    # Clave que tu app debe usar para pasar el texto del usuario.
            history_messages_key="chat_history",  # Clave donde se pasará el historial de la conversación.
            output_messages_key="answer"   # Clave donde se almacenará la respuesta del modelo.
        )
