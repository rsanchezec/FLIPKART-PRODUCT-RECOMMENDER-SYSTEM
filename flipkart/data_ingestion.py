
from langchain_astradb import AstraDBVectorStore  # Vector store de LangChain para DataStax Astra DB (almacenará embeddings).
from langchain_huggingface import HuggingFaceEndpointEmbeddings  # Generador de embeddings usando un endpoint de Hugging Face Inference.
from flipkart.data_converter import DataConverter  # Clase que convierte el CSV en una lista de Document (texto + metadatos).
from flipkart.config import Config  # Configuración centralizada (modelos, endpoints, tokens, keyspace, etc.).

class DataIngestor:  # Orquestador de la ingesta: crea embeddings, vector store y sube los documentos.
    def __init__(self):
        self.embedding = HuggingFaceEndpointEmbeddings(model=Config.EMBEDDING_MODEL)  # Instancia el modelo de embeddings definido en Config.

        self.vstore = AstraDBVectorStore(                 # Inicializa el vector store en Astra DB (base tipo vector para búsquedas semánticas).
            embedding=self.embedding,                     # Usa el generador de embeddings anterior para indexar/buscar.
            collection_name="flipkart_database",          # Nombre de la colección (tabla) donde se guardan los vectores.
            api_endpoint=Config.ASTRA_DB_API_ENDPOINT,    # Endpoint HTTP de la API de Astra DB.
            token=Config.ASTRA_DB_APPLICATION_TOKEN,      # Token de autenticación para acceder a Astra DB.
            namespace=Config.ASTRA_DB_KEYSPACE            # Keyspace/namespace en el que se creará/leerá la colección.
        )

    def ingest(self, load_existing=True):                  # Método que realiza la ingesta; permite reutilizar una colección ya existente.
        if load_existing == True:                          # Si se indica reutilizar (valor por defecto)...
            return self.vstore                             # ...simplemente devuelve el vector store sin volver a cargar datos.

        docs = DataConverter("data/flipkart_product_review.csv").convert()  # Convierte el CSV en Document[] (review como texto, producto como metadato).

        self.vstore.clear()                                # Vacía todos los embeddings y documentos sin borrar la colección
        self.vstore.add_documents(docs)                    # Inserta los documentos en la colección: calcula embeddings y los persiste en Astra DB.

        return self.vstore                                 # Devuelve el vector store listo para realizar búsquedas semánticas.



