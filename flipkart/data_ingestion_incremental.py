import hashlib
from typing import List, Set
from langchain_astradb import AstraDBVectorStore
from langchain_huggingface import HuggingFaceEndpointEmbeddings
from langchain_core.documents import Document
from flipkart.data_converter import DataConverter
from flipkart.config import Config

class DataIngestorIncremental:
    def __init__(self):
        self.embedding = HuggingFaceEndpointEmbeddings(model=Config.EMBEDDING_MODEL)
        
        self.vstore = AstraDBVectorStore(
            embedding=self.embedding,
            collection_name="flipkart_database",
            api_endpoint=Config.ASTRA_DB_API_ENDPOINT,
            token=Config.ASTRA_DB_APPLICATION_TOKEN,
            namespace=Config.ASTRA_DB_KEYSPACE
        )

    def _generate_document_hash(self, doc: Document) -> str:
        """Genera un hash único basado en el contenido y metadatos del documento"""
        content = f"{doc.page_content}_{doc.metadata.get('product_name', '')}"
        return hashlib.md5(content.encode('utf-8')).hexdigest()

    def _get_existing_document_hashes(self) -> Set[str]:
        """Obtiene los hashes de todos los documentos existentes en la BD"""
        try:
            # Busca todos los documentos existentes usando una consulta vacía
            existing_docs = self.vstore.similarity_search("", k=10000)  # k alto para obtener todos
            existing_hashes = set()
            
            for doc in existing_docs:
                doc_hash = self._generate_document_hash(doc)
                existing_hashes.add(doc_hash)
            
            return existing_hashes
        except Exception as e:
            print(f"Error obteniendo documentos existentes: {e}")
            return set()

    def _filter_new_documents(self, new_docs: List[Document]) -> List[Document]:
        """Filtra solo los documentos que no existen en la BD"""
        existing_hashes = self._get_existing_document_hashes()
        new_documents = []
        
        for doc in new_docs:
            doc_hash = self._generate_document_hash(doc)
            if doc_hash not in existing_hashes:
                new_documents.append(doc)
        
        return new_documents

    def ingest_incremental(self, file_path: str = "data/flipkart_product_review.csv") -> AstraDBVectorStore:
        """Ingesta solo documentos nuevos que no existen en la BD"""
        print("Iniciando ingesta incremental...")
        
        # Convierte el CSV a documentos
        docs = DataConverter(file_path).convert()
        print(f"Documentos en CSV: {len(docs)}")
        
        # Filtra solo documentos nuevos
        new_docs = self._filter_new_documents(docs)
        print(f"Documentos nuevos detectados: {len(new_docs)}")
        
        if new_docs:
            # Agrega solo los documentos nuevos
            self.vstore.add_documents(new_docs)
            print(f"✅ {len(new_docs)} documentos nuevos agregados a la BD")
        else:
            print("ℹ️ No hay documentos nuevos para agregar")
        
        return self.vstore

    def ingest_full_refresh(self, file_path: str = "data/flipkart_product_review.csv") -> AstraDBVectorStore:
        """Reemplaza completamente todos los datos (como el método original mejorado)"""
        print("Iniciando ingesta completa (refresh)...")
        
        docs = DataConverter(file_path).convert()
        print(f"Procesando {len(docs)} documentos...")
        
        # Borra toda la colección y vuelve a crear
        self.vstore.delete_collection()
        self.vstore.add_documents(docs)
        
        print(f"✅ Colección recreada con {len(docs)} documentos")
        return self.vstore

    def get_stats(self) -> dict:
        """Retorna estadísticas de la BD"""
        try:
            existing_docs = self.vstore.similarity_search("", k=10000)
            total_docs = len(existing_docs)
            
            # Contabiliza productos únicos
            products = set()
            for doc in existing_docs:
                product_name = doc.metadata.get('product_name', 'Unknown')
                products.add(product_name)
            
            return {
                "total_documents": total_docs,
                "unique_products": len(products),
                "collection_name": "flipkart_database"
            }
        except Exception as e:
            return {"error": str(e)}