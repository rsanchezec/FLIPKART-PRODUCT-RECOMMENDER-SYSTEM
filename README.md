# 🛒 Sistema de Recomendación de Productos Flipkart con RAG

![Python](https://img.shields.io/badge/Python-3.10-blue.svg)
![Flask](https://img.shields.io/badge/Flask-2.0+-green.svg)
![LangChain](https://img.shields.io/badge/LangChain-Latest-orange.svg)
![Docker](https://img.shields.io/badge/Docker-Containerized-blue.svg)
![Kubernetes](https://img.shields.io/badge/Kubernetes-Ready-blue.svg)
![Prometheus](https://img.shields.io/badge/Prometheus-Monitoring-red.svg)
![Grafana](https://img.shields.io/badge/Grafana-Dashboards-orange.svg)

## 📋 Descripción del Proyecto

Este proyecto implementa un sistema inteligente de recomendación de productos utilizando **Retrieval-Augmented Generation (RAG)** para analizar reseñas de productos de Flipkart. El sistema combina la potencia de los modelos de lenguaje con búsqueda semántica para proporcionar recomendaciones personalizadas y respuestas contextuales sobre productos.

### ✨ Características Principales

- 🤖 **Chatbot Inteligente**: Interfaz conversacional para consultas de productos
- 🔍 **Búsqueda Semántica**: Utiliza embeddings para encontrar productos relevantes
- 📊 **Análisis de Reseñas**: Procesa y analiza reseñas de productos en tiempo real
- 🚀 **Escalabilidad**: Implementación con Kubernetes para alta disponibilidad
- 📈 **Monitoreo**: Integración completa con Prometheus y Grafana
- 🔒 **Seguridad**: Gestión segura de secrets y variables de entorno

## 🏗️ Arquitectura del Sistema

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           ARQUITECTURA DEL SISTEMA                      │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐                 │
│  │   Usuario   │───▶│    Flask    │───▶│   RAG Chain │                 │
│  │  (Frontend) │    │   Web App   │    │  (LangChain)│                 │
│  └─────────────┘    └─────────────┘    └─────────────┘                 │
│                            │                   │                        │
│                            ▼                   ▼                        │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐                 │
│  │ Prometheus  │◀───│  Métricas   │    │   Groq LLM  │                 │
│  │ Monitoring  │    │ /metrics    │    │   (Chat)    │                 │
│  └─────────────┘    └─────────────┘    └─────────────┘                 │
│         │                                      │                        │
│         ▼                                      ▼                        │
│  ┌─────────────┐                      ┌─────────────┐                  │
│  │   Grafana   │                      │ Vector Store│                  │
│  │ Dashboards  │                      │ (Astra DB)  │                  │
│  └─────────────┘                      └─────────────┘                  │
│                                               │                         │
│                                               ▼                         │
│                                       ┌─────────────┐                  │
│                                       │ HuggingFace │                  │
│                                       │ Embeddings  │                  │
│                                       └─────────────┘                  │
└─────────────────────────────────────────────────────────────────────────┘
```

### 🔧 Componentes Principales

#### 1. **Frontend & API Layer**
- **Flask Web Application** (`app.py`): Servidor web principal con endpoints REST
- **Templates HTML** (`templates/`): Interfaz de usuario para el chatbot
- **Static Assets** (`static/`): Archivos CSS y recursos estáticos

#### 2. **RAG (Retrieval-Augmented Generation) System**
- **RAG Chain Builder** (`flipkart/rag_chain.py`): Orquesta la cadena de recuperación y generación
- **Data Ingestion** (`flipkart/data_ingestion.py`): Procesa y vectoriza las reseñas de productos
- **Data Converter** (`flipkart/data_converter.py`): Convierte CSV a documentos estructurados

#### 3. **Vector Database & Embeddings**
- **AstraDB Vector Store**: Base de datos vectorial para búsqueda semántica
- **HuggingFace Embeddings**: Generación de embeddings para productos y consultas

#### 4. **LLM Integration**
- **Groq Chat Model**: Modelo de lenguaje para generar respuestas contextuales
- **History Management**: Mantenimiento del historial de conversación

#### 5. **Monitoring & Observability**
- **Prometheus**: Recolección de métricas de aplicación
- **Grafana**: Visualización y dashboards de monitoreo

#### 6. **Infrastructure**
- **Docker**: Containerización de la aplicación
- **Kubernetes**: Orquestación y escalabilidad
- **Google Cloud Platform**: Plataforma de deployment

## 📂 Estructura del Proyecto

```
FLIPKART-PRODUCT-RECOMMENDER/
├── 📁 flipkart/                    # Módulo principal de la aplicación
│   ├── __init__.py                 # Inicialización del paquete
│   ├── config.py                   # Configuraciones centralizadas
│   ├── data_converter.py           # Conversión de datos CSV a documentos
│   ├── data_ingestion.py           # Ingesta de datos al vector store
│   ├── data_ingestion_incremental.py    # Ingesta incremental de datos
│   ├── data_ingestion_incremental_v1.py # Versión alternativa de ingesta
│   ├── rag_chain.py               # Construcción de la cadena RAG
│   └── rag_chain_Azure.py         # Implementación para Azure (alternativa)
│
├── 📁 data/                        # Datos del proyecto
│   └── flipkart_product_review.csv # Dataset de reseñas de productos
│
├── 📁 templates/                   # Templates HTML
│   └── index.html                  # Interfaz del chatbot
│
├── 📁 static/                      # Archivos estáticos
│   └── style.css                   # Estilos CSS
│
├── 📁 utils/                       # Utilidades del proyecto
│   ├── __init__.py                 # Inicialización del paquete
│   ├── custom_exception.py         # Manejo de excepciones personalizadas
│   └── logger.py                   # Sistema de logging
│
├── 📁 prometheus/                  # Configuración de Prometheus
│   ├── prometheus-configmap.yaml   # ConfigMap para Prometheus
│   └── prometheus-deployment.yaml  # Deployment de Prometheus
│
├── 📁 grafana/                     # Configuración de Grafana
│   └── grafana-deployment.yaml     # Deployment de Grafana
│
├── 🐳 Dockerfile                   # Imagen Docker de la aplicación
├── ⚓ flask-deployment.yaml        # Deployment de Kubernetes
├── 📄 app.py                       # Aplicación Flask principal
├── 📋 requirements.txt             # Dependencias de Python
├── ⚙️ setup.py                     # Configuración del paquete Python
└── 📖 README.md                    # Documentación del proyecto
```

## 🛠️ Stack Tecnológico

### **Backend & AI/ML**
- **Python 3.10**: Lenguaje base del proyecto
- **Flask**: Framework web para la API REST
- **LangChain**: Framework para aplicaciones LLM
- **Groq**: Proveedor de modelos de lenguaje
- **HuggingFace**: Modelos de embeddings
- **AstraDB**: Base de datos vectorial

### **Monitoreo & Observabilidad**
- **Prometheus**: Métricas y monitoreo
- **Grafana**: Dashboards y visualización

### **Infrastructure & DevOps**
- **Docker**: Containerización
- **Kubernetes**: Orquestación de contenedores
- **Google Cloud Platform**: Plataforma cloud

### **Frontend**
- **HTML/CSS**: Interfaz de usuario
- **JavaScript**: Interactividad del cliente

## 🚀 Guía de Deployment en Google Cloud

### 1. Configuración Inicial

#### Subir código a GitHub
```bash
# Subir el proyecto a tu repositorio de GitHub
git init
git add .
git commit -m "Initial commit - Flipkart Product Recommender"
git branch -M main
git remote add origin https://github.com/tu-usuario/FLIPKART-PRODUCT-RECOMMENDER.git
git push -u origin main
```

#### Crear Dockerfile
El proyecto ya incluye un `Dockerfile` optimizado para la aplicación Flask.

#### Crear archivo de Deployment de Kubernetes
Renombrar `flask-deployment.yaml` a `llmops-k8s.yaml`:
```bash
mv flask-deployment.yaml llmops-k8s.yaml
```

### 2. Crear Instancia de VM en Google Cloud

1. **Ir a VM Instances** y hacer clic en "Create Instance"
2. **Configuración de la instancia:**
   - **Nombre:** `flipkart-recommender-vm`
   - **Tipo de máquina:**
     - Serie: E2
     - Preset: Standard
     - Memoria: 16 GB RAM
   - **Disco de arranque:**
     - Cambiar tamaño a 256 GB
     - Imagen: Ubuntu 24.04 LTS
   - **Networking:**
     - Habilitar tráfico HTTP y HTTPS
3. **Crear la instancia**

### 3. Conectar a la VM

Usar la opción SSH proporcionada para conectarse a la VM desde el navegador.

### 4. Configurar la Instancia VM

#### Clonar el repositorio de GitHub
```bash
git clone https://github.com/tu-usuario/FLIPKART-PRODUCT-RECOMMENDER.git
ls
cd FLIPKART-PRODUCT-RECOMMENDER
ls  # Deberías ver el contenido de tu proyecto
```

#### Instalar Docker
```bash
# Buscar: "Install Docker on Ubuntu"
# Abrir el primer sitio web oficial de Docker (docs.docker.com)
# Copiar y pegar el primer bloque de comandos grandes

curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Ejecutar el comando de prueba de Docker:
docker run hello-world
```

#### Ejecutar Docker sin sudo
```bash
# En la misma página, ir a: "Post-installation steps for Linux"
# Pegar los 4 comandos uno por uno para permitir Docker sin sudo

sudo groupadd docker
sudo usermod -aG docker $USER
newgrp docker
docker run hello-world  # Comando de prueba
```

#### Habilitar Docker para iniciar en el arranque
```bash
# En la misma página, ir a: "Configure Docker to start on boot"
# Copiar y pegar el bloque de comandos (2 comandos):

sudo systemctl enable docker.service
sudo systemctl enable containerd.service
```

#### Verificar la configuración de Docker
```bash
systemctl status docker       # Deberías ver "active (running)"
docker ps                     # No debería haber contenedores ejecutándose
docker ps -a                  # Debería mostrar el contenedor "hello-world" exited
```

### 5. Configurar Minikube dentro de la VM

#### Instalar Minikube
```bash
# Buscar en el navegador: Install Minikube
# Abrir el primer sitio oficial (minikube.sigs.k8s.io)
# Elegir:
# - OS: Linux
# - Architecture: x86
# - Seleccionar Binary download

curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
sudo install minikube-linux-amd64 /usr/local/bin/minikube && rm minikube-linux-amd64
```

#### Iniciar el cluster de Minikube
```bash
minikube start
# Esto usa Docker internamente, por eso se instaló Docker primero
```

#### Instalar kubectl
```bash
# Buscar: Install kubectl
# Ejecutar el primer comando con curl de la documentación oficial de Kubernetes

curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl.sha256"
echo "$(cat kubectl.sha256)  kubectl" | sha256sum --check

# En lugar de instalarlo manualmente, ir a la sección Snap (abajo en la misma página)
sudo snap install kubectl --classic

# Verificar la instalación:
kubectl version --client
```

#### Verificar el estado de Minikube
```bash
minikube status         # Debería mostrar todos los componentes ejecutándose
kubectl get nodes       # Debería mostrar el nodo minikube
kubectl cluster-info    # Información del cluster
docker ps               # El contenedor de minikube debería estar ejecutándose
```

### 6. Interconectar GitHub en VSCode y en la VM

```bash
git config --global user.email "tu-email@gmail.com"
git config --global user.name "tu-usuario"

git add .
git commit -m "Deploy configuration updates"
git push origin main
```
Cuando se solicite:
- **Username:** tu-usuario
- **Password:** GitHub token (pegar, es invisible)

### 7. Construir y Deployar tu APP en la VM

#### Apuntar Docker a Minikube
```bash
eval $(minikube docker-env)

docker build -t flask-app:latest .
```

#### Crear secrets de Kubernetes
```bash
kubectl create secret generic llmops-secrets \
  --from-literal=GROQ_API_KEY="tu_groq_api_key" \
  --from-literal=ASTRA_DB_APPLICATION_TOKEN="tu_astra_token" \
  --from-literal=ASTRA_DB_KEYSPACE="default_keyspace" \
  --from-literal=ASTRA_DB_API_ENDPOINT="tu_astra_endpoint" \
  --from-literal=HF_TOKEN="tu_huggingface_token" \
  --from-literal=HUGGINGFACEHUB_API_TOKEN="tu_huggingface_token"
```

#### Aplicar el deployment
```bash
kubectl apply -f llmops-k8s.yaml

kubectl get pods
# Verás los pods ejecutándose

# Exponer la aplicación
kubectl port-forward svc/flask-service 5000:80 --address 0.0.0.0
```

#### Acceder a la aplicación
Ahora copia la IP externa y `:5000` para ver tu aplicación allí.

### 8. MONITOREO CON PROMETHEUS Y GRAFANA

#### Abrir otra terminal de VM
```bash
kubectl create namespace monitoring

kubectl get ns
```

#### Desplegar Prometheus
```bash
kubectl apply -f prometheus/prometheus-configmap.yaml

kubectl apply -f prometheus/prometheus-deployment.yaml
```

#### Desplegar Grafana
```bash
kubectl apply -f grafana/grafana-deployment.yaml
```

#### Exponer Prometheus
```bash
# Verificar también la salud de los targets
# En IP:9090
kubectl port-forward --address 0.0.0.0 svc/prometheus-service -n monitoring 9090:9090
```

#### Exponer Grafana
```bash
# Usuario:Contraseña --> admin:admin
kubectl port-forward --address 0.0.0.0 svc/grafana-service -n monitoring 3000:3000
```

### 9. Configurar Grafana

1. **Ir a Settings > Data Sources > Add Data Source**
2. **Elegir Prometheus**
3. **URL:** `http://prometheus-service.monitoring.svc.cluster.local:9090`
4. **Hacer clic en Save & Test**
5. **Mensaje de éxito verde mostrado**

#### Crear Dashboard
Ahora crear un dashboard para diferentes visualizaciones. Ver el video del curso para detalles específicos de configuración.

## 🔐 Variables de Entorno Requeridas

```bash
# API Keys requeridas
GROQ_API_KEY=tu_clave_de_groq
HF_TOKEN=tu_token_de_huggingface
HUGGINGFACEHUB_API_TOKEN=tu_token_de_huggingface

# Configuración de AstraDB
ASTRA_DB_APPLICATION_TOKEN=tu_token_de_astra
ASTRA_DB_KEYSPACE=default_keyspace
ASTRA_DB_API_ENDPOINT=tu_endpoint_de_astra
```

## 📊 Métricas y Monitoreo

El sistema incluye métricas integradas con Prometheus:

- **Contador de Requests HTTP**: Monitorea todas las solicitudes a la aplicación
- **Métricas de Rendimiento**: Tiempo de respuesta y latencia
- **Métricas de Sistema**: Uso de CPU, memoria y red
- **Métricas de Base de Datos**: Conexiones y consultas al vector store

### Dashboards de Grafana Recomendados

1. **Dashboard de Aplicación**: Requests, errores, latencia
2. **Dashboard de Sistema**: CPU, memoria, disco, red
3. **Dashboard de Base de Datos**: Conexiones, consultas, performance
4. **Dashboard de Kubernetes**: Pods, servicios, deployments

## 🤝 Contribución

1. Fork el proyecto
2. Crear una branch de feature (`git checkout -b feature/AmazingFeature`)
3. Commit los cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la branch (`git push origin feature/AmazingFeature`)
5. Abrir un Pull Request

## 📄 Licencia

Distribuido bajo la Licencia MIT. Ver `LICENSE` para más información.

## 📞 Contacto

**Desarrollador**: Tu Nombre  
**Email**: tu-email@ejemplo.com  
**Proyecto Link**: [https://github.com/tu-usuario/FLIPKART-PRODUCT-RECOMMENDER](https://github.com/tu-usuario/FLIPKART-PRODUCT-RECOMMENDER)

## 🙏 Agradecimientos

- [LangChain](https://langchain.com/) por el framework RAG
- [Groq](https://groq.com/) por los modelos de lenguaje
- [HuggingFace](https://huggingface.co/) por los modelos de embeddings
- [DataStax Astra](https://astra.datastax.com/) por la base de datos vectorial
- [Prometheus](https://prometheus.io/) & [Grafana](https://grafana.com/) por el monitoreo

---

⭐ **¡Si este proyecto te ha sido útil, por favor deja una estrella!** ⭐