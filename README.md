# Verificador de Processos Judiciais (Case JusCash)

Aplicação de referência para análise automatizada de processos judiciais, com foco na
decisão de compra de créditos, utilizando **LLM** como componente obrigatório de decisão.

## Contexto de Negócio

A empresa compra créditos de processos judiciais contra a Fazenda Pública e precisa
avaliar se um processo é elegível com base em uma política interna (POL-1 a POL-8).
Este projeto recebe o JSON de um processo, chama um LLM para aplicar as regras e
retorna uma decisão estruturada:

- `approved`
- `rejected`
- `incomplete`

sempre com justificativa e citações às políticas utilizadas.

## Arquitetura (resumo)

```text
Cliente (UI Streamlit) ──► Serviço de Verificação (FastAPI)
                                  │
                                  ▼
                           Módulo de Verificação
                                  │
                                  ▼
                             Cliente LLM (OpenAI)
                                  │
                                  ▼
                          Decisão + Logs + Metadata
```

- Backend: Python + FastAPI
- UI: Streamlit
- LLM: OpenAI (modelo configurável por env)
- Observabilidade: logging estruturado, integração opcional com LangSmith
- Container: Docker (pronto para Railway/Render)

## Tecnologias

- Python 3.11
- FastAPI
- Streamlit
- Pydantic
- OpenAI API
- LangSmith (opcional)
- Docker
- Pytest

## Como Rodar Localmente (sem Docker)

1. Crie um ambiente virtual:

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   ```

2. Instale as dependências:

   ```bash
   pip install -r requirements.txt
   ```

3. Exporte as variáveis de ambiente necessárias:

   ```bash
   export OPENAI_API_KEY="sua_chave_aqui"
   export LLM_MODEL_NAME="gpt-4.1-mini"
   ```

4. Suba a API:

   ```bash
   uvicorn app.api.main:app --reload
   ```

   A API ficará disponível em `http://localhost:8000`.

5. Suba a UI (opcional):

   ```bash
   streamlit run app/ui/app_streamlit.py
   ```

   A interface ficará disponível em `http://localhost:8501`.

## Como Rodar com Docker

```bash
docker build -t verificador-processos .
docker run -p 8000:8000 -e OPENAI_API_KEY="sua_chave" verificador-processos
```

Acesse:

- API: `http://localhost:8000`
- Documentação OpenAPI/Swagger: `http://localhost:8000/docs`

## Endpoints da API

- `GET /health`  
  Retorna `{ "status": "ok" }`.

- `POST /v1/process/verify`  
  Corpo (exemplo):

  ```json
  {
    "numeroProcesso": "0001234-56.2023.4.05.8100",
    "classe": "Cumprimento de Sentença contra a Fazenda Pública",
    "orgaoJulgador": "19ª VARA FEDERAL - SOBRAL/CE",
    "ultimaDistribuicao": "2024-11-18T23:15:44.130Z",
    "assunto": "Rural (Art. 48/51)",
    "segredoJustica": false,
    "justicaGratuita": true,
    "siglaTribunal": "TRF5",
    "esfera": "Federal",
    "documentos": [],
    "movimentos": []
  }
  ```

  Resposta (exemplo):

  ```json
  {
    "numeroProcesso": "0001234-56.2023.4.05.8100",
    "decision": "approved",
    "rationale": "Trânsito em julgado comprovado, fase de execução iniciada e valor de condenação adequado.",
    "policy_citations": ["POL-1", "POL-2"],
    "metadata": {
      "model_name": "gpt-4.1-mini",
      "prompt_version": "v1",
      "latency_ms": 1234.56
    }
  }
  ```

## Variáveis de Ambiente

- `OPENAI_API_KEY` (obrigatória)
- `LLM_MODEL_NAME` (opcional, default `gpt-4.1-mini`)
- `PROMPT_VERSION` (opcional, default `v1`)
- `LANGSMITH_API_KEY` e `LANGSMITH_PROJECT` (opcionais)

## Limitações e Próximos Passos

- RAG ainda é simplificado (uso direto do texto das políticas em memória).
- Não há autenticação/autorização na API.
- UI está focada em testes internos (poderia ser unificada com a API em produção).
- Poderíamos adicionar:
  - testes mais abrangentes;
  - cache de resultados;
  - monitoramento completo via LangSmith + dashboards.
