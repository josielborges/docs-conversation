# NotebookLM Clone

Sistema básico similar ao NotebookLM usando Python, Vue.js e Gemini.

## Funcionalidades

- Upload de múltiplos arquivos (PDF, DOCX, TXT)
- Chat sobre os documentos usando RAG
- Limpeza de documentos

## Configuração

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou venv\Scripts\activate  # Windows
pip install -r requirements.txt

# Configure a API key do Gemini
export GEMINI_API_KEY="sua-chave-aqui"

# Inicie o servidor
uvicorn main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Uso

1. Acesse http://localhost:5173
2. Faça upload dos seus documentos
3. Comece a fazer perguntas sobre o conteúdo

## Tecnologias

- **Backend**: FastAPI, ChromaDB (RAG), Gemini API
- **Frontend**: Vue.js 3, Vite, Axios
