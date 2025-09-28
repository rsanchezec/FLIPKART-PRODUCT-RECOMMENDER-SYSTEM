from flask import render_template, Flask, request, Response  # Flask para construir la aplicación web y manejar solicitudes/respuestas.
from prometheus_client import Counter, generate_latest       # Prometheus para métricas (contadores y exportación de datos).
from flipkart.data_ingestion import DataIngestor             # Clase que ingesta datos y construye el vector store.
from flipkart.rag_chain_Azure import RAGChainBuilder         # Clase que arma la cadena RAG (retriever + modelo + historial).

from dotenv import load_dotenv, find_dotenv  # Para cargar variables de entorno desde el archivo .env
load_dotenv()                   # Carga las variables definidas en .env al entorno del sistema.

# Definición de un contador de métricas para Prometheus (cuenta todas las solicitudes HTTP recibidas).
REQUEST_COUNT = Counter("http_requests_total", "Total HTTP Request")


def create_app():
    # Crea una aplicación Flask
    app = Flask(__name__)

    # Inicializa el vector store desde Astra DB. 
    # load_existing=True significa que usa la colección ya existente en lugar de volver a insertar documentos.
    vector_store = DataIngestor().ingest(load_existing=True)

    # Construye la cadena RAG con historial de conversación usando el vector store.
    rag_chain = RAGChainBuilder(vector_store).build_chain()

    # Ruta principal de la aplicación: renderiza el HTML inicial (index.html).
    @app.route("/")
    def index():
        REQUEST_COUNT.inc()  # Incrementa el contador de Prometheus cada vez que alguien accede a esta ruta.
        return render_template("index.html")  # Devuelve la plantilla HTML al navegador.
    
    # Ruta para obtener la respuesta del chatbot (se accede con POST desde el frontend).
    @app.route("/get", methods=["POST"])
    def get_response():
        user_input = request.form["msg"]  # Obtiene el mensaje del usuario enviado desde el formulario HTML.

        # Llama a la cadena RAG, pasándole la entrada del usuario y el session_id.
        # "session_id" asegura que se mantenga un historial de conversación único para el usuario.
        response = rag_chain.invoke(
            {"input": user_input},  # La clave "input" es la entrada del usuario que consumirá el RAGChainBuilder.
            config={"configurable": {"session_id": "user-session"}}  # Configura el ID de sesión.
        )["answer"]  # Toma únicamente la parte "answer" de la respuesta del modelo.

        return response  # Devuelve la respuesta al cliente (el navegador).
    
    # Ruta de métricas de Prometheus. Expone las métricas en formato de texto plano.
    @app.route("/metrics")
    def metrics():
        return Response(generate_latest(), mimetype="text/plain")
    
    return app  # Devuelve la aplicación Flask construida.


# Punto de entrada del script: arranca el servidor web si se ejecuta directamente este archivo.
if __name__ == "__main__":
    app = create_app()  # Crea la app usando la función anterior.
    app.run(host="0.0.0.0", port=5000, debug=True)  
    # Lanza el servidor en todas las interfaces (0.0.0.0), puerto 5000, en modo debug.
