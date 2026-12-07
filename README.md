# Lumio Agent

Serviço de API desenvolvido em **FastAPI** e **Pydantic AI** para extração estruturada de dados de faturas de energia elétrica (com foco em faturas da Enel) para a plataforma **Lumio**.

O serviço recebe arquivos de fatura em PDF ou imagem, executa validações de formato, tamanho e integridade binária, processa o documento por meio de um agente multimodal de IA e retorna os dados normalizados em JSON.

## Tecnologias

- **Python 3.14**
- **FastAPI** e **Uvicorn**
- **Pydantic v2** e **Pydantic Settings**
- **Pydantic AI** (`pydantic-ai-slim[openai]`) utilizando o modelo `gemini-3.1-flash-lite` via provedor compatível com OpenAI
- **Docker** (imagem `python:3.14-slim`, usuário não-root e `HEALTHCHECK` configurado)

## Estrutura do Projeto

```text
.
├── Core/
│   ├── config.py              # Carregamento e validação de variáveis de ambiente
│   ├── exception_handlers.py  # Mapeamento global de exceções para respostas HTTP
│   └── middleware.py          # Configuração de CORS
├── Exceptions/
│   ├── InvoiceExecptions.py   # Exceções de validação de arquivo e conteúdo
│   └── ModelExceptions.py     # Exceções de comunicação e execução do modelo de IA
├── Worker/
│   ├── Input/
│   │   └── system.md          # Prompt de sistema com regras de extração e normalização
│   ├── AgentWorker.py         # Configuração do modelo e do agente Pydantic AI
│   ├── Controller.py          # Endpoints do módulo Worker
│   ├── Schemas.py             # Schemas Pydantic de saída (WorkerOut e AgentOut)
│   ├── Services.py            # Orquestração de validações, chamada ao agente e erros
│   └── Validators.py          # Validações de MIME type, tamanho, integridade e conteúdo
├── main.py                    # Ponto de entrada da aplicação FastAPI e rota /health
├── requirements.txt           # Dependências Python
├── Dockerfile                 # Imagem de produção
└── .env.example               # Modelo de variáveis de ambiente
```

## Pré-requisitos

- **Python 3.14+** (para execução local) ou **Docker**
- Credenciais de acesso a um roteador/provedor compatível com a API OpenAI (`ROUTER_API_KEY` e `ROUTER_BASE_URL`)

## Configuração

Copie o arquivo de exemplo e preencha as variáveis de ambiente:

```bash
cp .env.example .env
```

### Variáveis de ambiente

| Variável | Obrigatória | Padrão | Descrição |
| --- | :---: | --- | --- |
| `ROUTER_API_KEY` | Sim | — | Chave de API do roteador/provedor de IA. |
| `ROUTER_BASE_URL` | Sim | — | URL base compatível com OpenAI (ex.: `https://router.nexforce.ai/v1`). |
| `CORS_ORIGINS` | Não | `http://localhost:3000,http://localhost:8080` | Origens permitidas separadas por vírgula. |
| `CORS_ALLOW_CREDENTIALS` | Não | `true` | Permite envio de credenciais via CORS. |
| `CORS_ALLOW_METHODS` | Não | `GET,POST,PUT,PATCH,DELETE,OPTIONS` | Métodos HTTP permitidos separados por vírgula. |
| `CORS_ALLOW_HEADERS` | Não | `Authorization,Content-Type` | Cabeçalhos permitidos separados por vírgula. |

> **Atenção:** `CORS_ALLOW_CREDENTIALS=true` não pode ser combinado com `*` em `CORS_ORIGINS`. A aplicação falhará na inicialização caso essa combinação seja configurada.

## Como Executar

### Localmente

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Com Docker

```bash
docker build -t lumio-agent .
docker run --rm -p 8000:8000 --env-file .env lumio-agent
```

Com o servidor em execução, a documentação interativa da API fica disponível em:

- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

## Endpoints da API

### `GET /health`

Verifica se o serviço está operacional.

**Resposta (`200 OK`):**

```json
{
  "status": "ok"
}
```

---

### `POST /worker/extrair`

Extrai os dados estruturados de uma fatura de energia elétrica enviada via `multipart/form-data`.

- **Campo do formulário:** `file` (obrigatório)
- **Formatos aceitos:** `application/pdf`, `image/png`, `image/jpeg`, `image/webp`
- **Tamanho máximo:** `15 MB`

**Exemplo de requisição (`curl`):**

```bash
curl -X POST http://localhost:8000/worker/extrair \
  -F "file=@fatura.pdf;type=application/pdf"
```

**Exemplo de resposta (`200 OK`):**

```json
{
  "uc": "123456789",
  "reference_month": "2026-09-01",
  "consumed_kwh": 350.0,
  "injected_kwh": 120.5,
  "used_balance_kwh": 85.0,
  "current_balance_kwh": 765.0,
  "credits_expiring_kwh": 0.0,
  "due_date": "2026-10-15",
  "notes": "Bandeira tarifária verde no período."
}
```

#### Campos retornados (`WorkerOut`)

Todos os campos podem retornar `null` quando a informação não constar no documento, estiver ilegível ou apresentar ambiguidade.

| Campo | Tipo | Descrição |
| --- | --- | --- |
| `uc` | `string \| null` | Código identificador da unidade consumidora (Instalação / UC). |
| `reference_month` | `string (date) \| null` | Mês de referência normalizado para o primeiro dia do mês (`YYYY-MM-01`). |
| `consumed_kwh` | `number \| null` | Total de energia consumida da rede elétrica no período (kWh). |
| `injected_kwh` | `number \| null` | Energia elétrica injetada na rede no período (kWh). |
| `used_balance_kwh` | `number \| null` | Créditos de energia utilizados no período (kWh). |
| `current_balance_kwh` | `number \| null` | Saldo atualizado de créditos de energia disponível após as movimentações (kWh). |
| `credits_expiring_kwh` | `number \| null` | Quantidade de créditos de energia a expirar no próximo mês/ciclo (kWh). |
| `due_date` | `string (date) \| null` | Data de vencimento da fatura (`YYYY-MM-DD`). |
| `notes` | `string \| null` | Avisos factuais explícitos na fatura não cobertos pelos demais campos (ex.: bandeira tarifária, reaviso de débito). |

## Validações e Tratamento de Erros

Antes e depois da chamada ao modelo de IA, o serviço aplica as seguintes validações:

1. **Formato (MIME type):** aceita apenas PDF, PNG, JPEG e WebP.
2. **Tamanho:** rejeita arquivos vazios ou maiores que 15 MB.
3. **Integridade binária:** valida assinatura e estrutura do arquivo (cabeçalho/rodapé PDF, chunks e CRC de PNG, marcadores SOI/EOI de JPEG e cabeçalho RIFF/WEBP).
4. **Validação semântica:** o agente verifica se o documento realmente corresponde a uma fatura de energia elétrica (`is_invoice`); caso contrário, a requisição é rejeitada.

Todas as respostas de erro seguem o formato `{"detail": "mensagem"}`:

| Status HTTP | Causa |
| :---: | --- |
| `400` | Arquivo vazio, corrompido ou incompatível com o `Content-Type` informado. |
| `413` | Arquivo excede 15 MB ou conteúdo ultrapassa a janela de contexto do modelo. |
| `415` | Tipo de arquivo não suportado. |
| `422` | O documento enviado não representa uma fatura de energia elétrica (ou payload inválido). |
| `429` | Limite de requisições ou cota do serviço de IA atingido. |
| `500` | Erro interno inesperado. |
| `502` | Falha de comunicação, erro interno ou resposta inválida do provedor de IA. |
| `503` | Serviço de IA temporariamente indisponível. |
| `504` | Tempo limite excedido ao aguardar resposta do serviço de IA. |
