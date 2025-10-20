from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
from typing import List
import os
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
import PyPDF2
import docx
import io
import traceback
import uuid
from dotenv import load_dotenv
import requests
from bs4 import BeautifulSoup
from database import Database
import base64

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-2.5-flash')

chroma_client = chromadb.Client(Settings(anonymized_telemetry=False))
db = Database()
notebooks = {}

@app.on_event("startup")
async def startup_event():
    saved_notebooks = db.get_all_notebooks()
    for nb in saved_notebooks:
        collection = chroma_client.get_or_create_collection(
            name=f"notebook_{nb['id']}",
            embedding_function=embedding_functions.DefaultEmbeddingFunction()
        )
        notebooks[nb['id']] = {"id": nb['id'], "name": nb['name'], "collection": collection}

class NotebookCreate(BaseModel):
    name: str

class ChatRequest(BaseModel):
    message: str
    conversation_id: str
    enabled_sources: List[str] = []

class ConversationCreate(BaseModel):
    title: str

class LinkRequest(BaseModel):
    url: str



def extract_text(file_content: bytes, filename: str) -> str:
    if filename.endswith('.pdf'):
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
        return "\n".join([page.extract_text() for page in pdf_reader.pages])
    elif filename.endswith('.docx'):
        doc = docx.Document(io.BytesIO(file_content))
        return "\n".join([para.text for para in doc.paragraphs])
    elif filename.endswith('.txt'):
        return file_content.decode('utf-8')
    return ""

def scrape_url(url: str) -> str:
    try:
        response = requests.get(url, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        for script in soup(["script", "style"]):
            script.decompose()
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        return '\n'.join(chunk for chunk in chunks if chunk)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error scraping URL: {str(e)}")

def chunk_text(text: str, chunk_size: int = 1000) -> List[str]:
    words = text.split()
    return [" ".join(words[i:i + chunk_size]) for i in range(0, len(words), chunk_size)]

@app.post("/notebooks")
async def create_notebook(notebook: NotebookCreate):
    notebook_id = str(uuid.uuid4())
    collection = chroma_client.get_or_create_collection(
        name=f"notebook_{notebook_id}",
        embedding_function=embedding_functions.DefaultEmbeddingFunction()
    )
    notebooks[notebook_id] = {"id": notebook_id, "name": notebook.name, "collection": collection}
    db.create_notebook(notebook_id, notebook.name)
    return {"id": notebook_id, "name": notebook.name}

@app.get("/notebooks")
async def list_notebooks():
    return db.get_all_notebooks()

@app.put("/notebooks/{notebook_id}")
async def rename_notebook(notebook_id: str, notebook: NotebookCreate):
    if notebook_id not in notebooks:
        raise HTTPException(status_code=404, detail="Notebook not found")
    notebooks[notebook_id]["name"] = notebook.name
    db.rename_notebook(notebook_id, notebook.name)
    return {"id": notebook_id, "name": notebook.name}

@app.delete("/notebooks/{notebook_id}")
async def delete_notebook(notebook_id: str):
    if notebook_id not in notebooks:
        raise HTTPException(status_code=404, detail="Notebook not found")
    chroma_client.delete_collection(f"notebook_{notebook_id}")
    del notebooks[notebook_id]
    db.delete_notebook(notebook_id)
    return {"message": "Notebook deleted"}

@app.post("/notebooks/{notebook_id}/upload")
async def upload_files(notebook_id: str, files: List[UploadFile] = File(...)):
    if notebook_id not in notebooks:
        raise HTTPException(status_code=404, detail="Notebook not found")
    
    collection = notebooks[notebook_id]["collection"]
    try:
        for file in files:
            content = await file.read()
            text = extract_text(content, file.filename)
            if not text:
                continue
            chunks = chunk_text(text)
            for i, chunk in enumerate(chunks):
                collection.add(
                    documents=[chunk],
                    metadatas=[{"filename": file.filename, "chunk": i}],
                    ids=[f"{file.filename}_{i}_{uuid.uuid4()}"]
                )
            db.add_source(notebook_id, file.filename, "file")
        return {"message": f"{len(files)} arquivo(s) processado(s) com sucesso"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/notebooks/{notebook_id}/add-link")
async def add_link(notebook_id: str, link: LinkRequest):
    if notebook_id not in notebooks:
        raise HTTPException(status_code=404, detail="Notebook not found")
    
    collection = notebooks[notebook_id]["collection"]
    try:
        text = scrape_url(link.url)
        if not text:
            raise HTTPException(status_code=400, detail="No content extracted from URL")
        
        chunks = chunk_text(text)
        for i, chunk in enumerate(chunks):
            collection.add(
                documents=[chunk],
                metadatas=[{"filename": link.url, "chunk": i}],
                ids=[f"{link.url}_{i}_{uuid.uuid4()}"]
            )
        db.add_source(notebook_id, link.url, "link", link.url)
        return {"message": "Link adicionado com sucesso"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/notebooks/{notebook_id}/conversations")
async def create_conversation(notebook_id: str, conversation: ConversationCreate):
    if notebook_id not in notebooks:
        raise HTTPException(status_code=404, detail="Notebook not found")
    conversation_id = str(uuid.uuid4())
    db.create_conversation(conversation_id, notebook_id, conversation.title)
    return {"id": conversation_id, "title": conversation.title}

@app.get("/notebooks/{notebook_id}/conversations")
async def get_conversations(notebook_id: str):
    if notebook_id not in notebooks:
        raise HTTPException(status_code=404, detail="Notebook not found")
    return db.get_conversations(notebook_id)

@app.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str):
    db.delete_conversation(conversation_id)
    return {"message": "Conversation deleted"}

@app.post("/conversations/{conversation_id}/chat")
async def chat(conversation_id: str, request: ChatRequest):
    try:
        db.add_chat_message(conversation_id, "user", request.message)
        
        # Find notebook_id from conversation
        notebook_id = None
        for nb_id in notebooks.keys():
            convs = db.get_conversations(nb_id)
            if any(c['id'] == conversation_id for c in convs):
                notebook_id = nb_id
                break
        
        if not notebook_id:
            raise HTTPException(status_code=404, detail="Notebook not found for this conversation")
        
        collection = notebooks[notebook_id]["collection"]
        
        count = collection.count()
        if count == 0:
            response_text = "Por favor, faça upload de documentos antes de fazer perguntas."
            db.add_chat_message(conversation_id, "assistant", response_text, [])
            return {"response": response_text, "sources": []}
        
        # Query with or without source filter
        if request.enabled_sources:
            results = collection.query(
                query_texts=[request.message], 
                n_results=min(3, count),
                where={"filename": {"$in": request.enabled_sources}}
            )
        else:
            results = collection.query(
                query_texts=[request.message], 
                n_results=min(3, count)
            )
        context = "\n\n".join(results['documents'][0]) if results['documents'][0] else ""
        
        prompt = f"""Com base nos seguintes documentos:

{context}

Responda a seguinte pergunta: {request.message}

Se a informação não estiver nos documentos, diga que não encontrou a informação."""

        response = model.generate_content(prompt)
        sources = list(set([meta['filename'] for meta in results['metadatas'][0]])) if results['metadatas'] else []
        
        db.add_chat_message(conversation_id, "assistant", response.text, sources)
        
        return {"response": response.text, "sources": sources}
    except Exception as e:
        print("\n=== ERRO NO CHAT ===")
        print(traceback.format_exc())
        print("===================\n")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/notebooks/{notebook_id}/sources")
async def get_sources(notebook_id: str):
    if notebook_id not in notebooks:
        raise HTTPException(status_code=404, detail="Notebook not found")
    return db.get_sources(notebook_id)

@app.get("/conversations/{conversation_id}/messages")
async def get_conversation_messages(conversation_id: str):
    return db.get_chat_history(conversation_id)

@app.get("/notebooks/{notebook_id}/summary")
async def get_summary(notebook_id: str):
    if notebook_id not in notebooks:
        raise HTTPException(status_code=404, detail="Notebook not found")
    
    summary = db.get_notebook_summary(notebook_id)
    return {"summary": summary or ""}

@app.post("/notebooks/{notebook_id}/generate-summary")
async def generate_summary(notebook_id: str):
    if notebook_id not in notebooks:
        raise HTTPException(status_code=404, detail="Notebook not found")
    
    collection = notebooks[notebook_id]["collection"]
    try:
        count = collection.count()
        if count == 0:
            summary_text = "Nenhuma fonte adicionada ainda. Adicione documentos ou links para gerar um resumo."
            db.update_notebook_summary(notebook_id, summary_text)
            return {"summary": summary_text}
        
        # Get sample content from all sources
        results = collection.query(
            query_texts=["resumo geral conteúdo principal"],
            n_results=min(10, count)
        )
        
        context = "\n\n".join(results['documents'][0]) if results['documents'][0] else ""
        sources = list(set([meta['filename'] for meta in results['metadatas'][0]])) if results['metadatas'] else []
        
        prompt = f"""Com base nos seguintes documentos, crie um resumo executivo abrangente:

{context}

O resumo deve:
- Identificar os principais tópicos e temas
- Destacar informações mais importantes
- Ser estruturado e fácil de ler
- Ter entre 200-300 palavras

Fontes: {', '.join(sources)}"""

        response = model.generate_content(prompt)
        db.update_notebook_summary(notebook_id, response.text)
        return {"summary": response.text, "sources": sources}
    except Exception as e:
        print("\n=== ERRO NO RESUMO ===")
        print(traceback.format_exc())
        print("===================\n")
        raise HTTPException(status_code=500, detail=str(e))

# Estante de Livros endpoints
@app.get("/estante/areas")
async def get_estante_areas():
    try:
        username = os.getenv("ESTANTE_USERNAME")
        password = os.getenv("ESTANTE_PASSWORD")
        
        if not username or not password:
            raise HTTPException(status_code=500, detail="Credenciais da Estante não configuradas")
        
        auth = base64.b64encode(f"{username}:{password}".encode()).decode()
        headers = {"Authorization": f"Basic {auth}"}

        print(headers)
        
        response = requests.get(
            "https://api-recursosdidaticos.senai.br/api/estante/areasTecnologicas",
            headers=headers,
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Erro ao buscar áreas: {str(e)}")

@app.get("/estante/areas/{area_id}/modalidades")
async def get_estante_modalidades(area_id: int):
    try:
        username = os.getenv("ESTANTE_USERNAME")
        password = os.getenv("ESTANTE_PASSWORD")
        
        if not username or not password:
            raise HTTPException(status_code=500, detail="Credenciais da Estante não configuradas")
        
        auth = base64.b64encode(f"{username}:{password}".encode()).decode()
        headers = {"Authorization": f"Basic {auth}"}
        
        response = requests.get(
            f"https://api-recursosdidaticos.senai.br/api/estante/areaTecnologica/{area_id}/modalidades",
            headers=headers,
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Erro ao buscar modalidades: {str(e)}")

@app.get("/estante/areas/{area_id}/modalidades/{modalidade_id}/livros")
async def get_estante_livros(area_id: int, modalidade_id: int):
    try:
        username = os.getenv("ESTANTE_USERNAME")
        password = os.getenv("ESTANTE_PASSWORD")
        
        if not username or not password:
            raise HTTPException(status_code=500, detail="Credenciais da Estante não configuradas")
        
        auth = base64.b64encode(f"{username}:{password}".encode()).decode()
        headers = {"Authorization": f"Basic {auth}"}
        
        response = requests.get(
            f"https://api-recursosdidaticos.senai.br/api/estante/areaTecnologica/{area_id}/modalidade/{modalidade_id}/livros",
            headers=headers,
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Erro ao buscar livros: {str(e)}")

class EstanteLivrosRequest(BaseModel):
    livros: List[dict]

@app.post("/notebooks/{notebook_id}/add-estante-livros")
async def add_estante_livros(notebook_id: str, request: EstanteLivrosRequest):
    if notebook_id not in notebooks:
        raise HTTPException(status_code=404, detail="Notebook not found")
    
    collection = notebooks[notebook_id]["collection"]
    username = os.getenv("ESTANTE_USERNAME")
    password = os.getenv("ESTANTE_PASSWORD")
    
    if not username or not password:
        raise HTTPException(status_code=500, detail="Credenciais da Estante não configuradas")
    
    auth = base64.b64encode(f"{username}:{password}".encode()).decode()
    headers = {"Authorization": f"Basic {auth}"}
    
    processed_count = 0
    
    try:
        for livro in request.livros:
            try:
                # Download book content
                response = requests.get(
                    f"https://api.recursosdidaticos.senai.br/api/estante/livros/{livro['driveId']}/download",
                    headers=headers,
                    timeout=30
                )
                response.raise_for_status()
                
                # Extract text from PDF
                text = extract_text(response.content, f"{livro['nome']}.pdf")
                if not text:
                    continue
                
                # Process and add to collection
                chunks = chunk_text(text)
                for i, chunk in enumerate(chunks):
                    collection.add(
                        documents=[chunk],
                        metadatas=[{"filename": livro['nome'], "chunk": i}],
                        ids=[f"{livro['nome']}_{i}_{uuid.uuid4()}"]
                    )
                
                # Add to database
                db.add_source(notebook_id, livro['nome'], "estante", livro['webViewLink'])
                processed_count += 1
                
            except Exception as e:
                print(f"Erro ao processar livro {livro['nome']}: {str(e)}")
                continue
        
        return {"message": f"{processed_count} livro(s) adicionado(s) com sucesso"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao processar livros: {str(e)}")
