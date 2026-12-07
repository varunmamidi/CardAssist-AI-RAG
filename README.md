
# CardAssist AI – Credit Card RAG Chatbot

## 1. Project Overview

CardAssist AI is a Retrieval-Augmented Generation
(RAG) chatbot designed to provide information about
Bank of America credit cards using indexed website
content.

The application combines web crawling, web scraping,
text preprocessing, semantic search, vector storage
and Large Language Models to generate context-grounded
responses.

Users can ask questions about credit card benefits,
rewards, annual fees, APR, promotional offers and
product comparisons through a Streamlit interface.

## 2. Project Objectives

- Discover relevant credit card web pages.
- Extract structured credit card information.
- Clean and preprocess website content.
- Generate text chunks and vector embeddings.
- Store embeddings in a persistent vector database.
- Implement semantic similarity-based retrieval.
- Generate context-grounded answers using an LLM.
- Support multi-turn conversations.
- Reduce hallucinations through prompt engineering.
- Implement validation and failure-mode handling.
- Provide an interactive chatbot interface.

## 3. Features

- Automated web crawling and scraping
- Dynamic content extraction using Playwright
- Structured JSON data storage
- Recursive text chunking
- Sentence Transformer embeddings
- Persistent ChromaDB vector storage
- Semantic similarity search
- History-aware question rewriting
- Intent classification
- Context-grounded answer generation
- Credit card comparisons
- Source attribution
- Conversation memory
- Sensitive information detection
- Off-topic question handling
- Ambiguous question clarification
- Missing information fallback
- User-friendly exception handling
- Interactive Streamlit frontend
- Conversation reset functionality

## 4. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Web Crawling | Requests, urllib |
| Web Scraping | BeautifulSoup |
| Dynamic Content Extraction | Playwright |
| Text Chunking | LangChain Text Splitters |
| Embedding Model | all-MiniLM-L6-v2 |
| Embedding Framework | Sentence Transformers |
| Vector Database | ChromaDB |
| LLM Provider | Groq Cloud |
| LLM Integration | LangChain ChatGroq |
| Data Storage | JSON, NumPy |
| Environment Configuration | python-dotenv |

## 5. System Architecture

### Data Ingestion Pipeline

Bank of America Website
        |
        v
Web Crawling and Scraping
        |
        v
Structured JSON Data
        |
        v
Data Cleaning and Preprocessing
        |
        v
Recursive Text Chunking
        |
        v
Sentence Transformer Embeddings
        |
        v
ChromaDB Vector Database

### Question Answering Pipeline

User Question (Streamlit)
        |
        v
Input and Privacy Validation
        |
        v
Intent Classification
        |
        v
History-Aware Question Rewriting
        |
        v
Question Embedding
        |
        v
ChromaDB Semantic Search
        |
        v
Similarity and Source Filtering
        |
        v
Prompt Construction
        |
        v
Groq Large Language Model
        |
        v
Response and Citation Validation
        |
        v
Answer and Sources (Streamlit)

## 6. Project Structure

```text
Assignment3_Web_Crawling_RAG/
|
|-- .streamlit/
|   |-- config.toml
|
|-- data/
|   |-- discovered_urls.json
|   |-- crawl_failures.json
|   |-- rendered_content.txt
|   |-- cleaned_cards.json
|   |-- chunks.json
|   |-- embeddings.npy
|   |-- embedding_chunk_ids.json
|
|-- vector_store/
|
|-- crawler.py
|-- preprocess.py
|-- chunking.py
|-- embeddings.py
|-- index.py
|-- retriever.py
|-- prompt_builder.py
|-- llm_service.py
|-- rag_api.py
|-- validators.py
|-- error_handler.py
|-- app.py
|
|-- scraped_cards.json
|-- rag_prompt.txt
|-- rag_strategy.md
|-- test_log.md
|-- requirements.txt
|-- README.md
|-- .env.example
|-- .gitignore
```

## 7. Module Responsibilities

| File | Responsibility |
|---|---|
| crawler.py | Website crawling and scraping |
| preprocess.py | Data cleaning and product extraction |
| chunking.py | Text chunk generation |
| embeddings.py | Embedding generation and validation |
| index.py | ChromaDB indexing |
| retriever.py | Semantic similarity search |
| prompt_builder.py | Context and prompt construction |
| llm_service.py | Groq LLM integration |
| rag_api.py | Complete RAG orchestration |
| validators.py | Input, privacy and response validation |
| error_handler.py | Exception handling |
| app.py | Streamlit user interface |
| rag_prompt.txt | System prompt and grounding rules |
| rag_strategy.md | RAG implementation strategy |
| test_log.md | Test results and known limitations |

## 8. Installation and Setup

### Prerequisites

- Python 3.12 or a compatible Python version
- pip
- Internet connection
- Groq Cloud API key
- Visual Studio Code (optional)

### Step 1: Open the Project

Open the project directory in a terminal.

### Step 2: Create a Virtual Environment

```powershell
python -m venv .venv
```

### Step 3: Activate the Virtual Environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Install Playwright Chromium

```bash
python -m playwright install chromium
```

### Step 6: Configure Environment Variables

Create a .env file using .env.example as a reference.

```dotenv
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile
```

Obtain an API key from:

https://console.groq.com/keys

The configured model must be available in the
user's Groq account.

Do not commit the actual .env file or API key
to version control.

## 9. Build the Knowledge Base

The project uses previously captured website data
to build the knowledge base.

If cleaned data, chunks and embeddings need to
be regenerated, execute the following commands
from the project root:

```bash
python preprocess.py
python chunking.py
python embeddings.py
python index.py
```

The embedding model may be downloaded automatically
during the first execution.

The vector database is created inside vector_store/.

### Optional Website Crawling

```bash
python crawler.py
```

Website crawling is subject to robots.txt,
access restrictions and website availability.

During development, the website returned HTTP 403
for a subsequent crawling attempt.

Previously captured website data was retained.
No access restrictions were bypassed.

The preprocessing pipeline requires the existing
scraped_cards.json and data/rendered_content.txt
files.

## 10. Run the Application

After building the vector database, execute:

```bash
streamlit run app.py
```

Alternatively:

```bash
python -m streamlit run app.py
```

Open the following URL in a browser:

http://localhost:8501

The application provides a chatbot interface,
example questions, source links, conversation
history and retrieval information.

## 11. Run Individual Modules

### Semantic Retrieval

```bash
python retriever.py
```

### Prompt Construction

```bash
python prompt_builder.py
```

### LLM Integration

```bash
python llm_service.py
```

### Complete RAG Pipeline

```bash
python rag_api.py
```

## 12. Dataset Summary

| Parameter | Value |
|---|---|
| Category records | 14 |
| Individual credit card records | 22 |
| Total cleaned records | 36 |
| Indexed product chunks | 105 |
| Chunk size | 800 characters |
| Chunk overlap | 150 characters |
| Embedding dimensions | 384 |
| Embedding shape | (105, 384) |
| Vector database | ChromaDB |
| Similarity metric | Cosine similarity |
| Top-K retrieval | 5 |
| Minimum similarity threshold | 0.35 |
| LLM temperature | 0 |
| Conversation history window | 6 messages |

The statistics reflect the dataset generated
during development.

## 13. RAG Implementation

### Web Crawling

The crawler discovers relevant Bank of America
credit card URLs using breadth-first search.

URL normalization, duplicate detection, domain
restrictions, robots.txt checks and request delays
are used to control crawling.

### Web Scraping

BeautifulSoup extracts textual website content.

Playwright is used to capture dynamically rendered
content when available.

### Data Preprocessing

The preprocessing module removes unwanted text,
normalizes characters, extracts individual card
information and handles duplicate product records.

### Text Chunking

RecursiveCharacterTextSplitter divides product
information into chunks of up to 800 characters
with a configured overlap of 150 characters.

Each chunk contains credit card identity and
source metadata.

### Embedding Generation

The all-MiniLM-L6-v2 Sentence Transformer model
converts text chunks into 384-dimensional vectors.

Embeddings are normalized and validated before
being stored in ChromaDB.

### Semantic Retrieval

User questions are converted into embeddings
using the same embedding model.

ChromaDB retrieves up to five relevant chunks
using cosine distance.

Chunks below the configured minimum cosine
similarity threshold are excluded.

### Prompt Augmentation

The retrieved documents, system instructions
and user question are combined into a grounded
prompt.

### Answer Generation

Groq Cloud generates natural language answers
using the retrieved context.

The system prompt instructs the model to avoid
unsupported claims and invented financial values.

## 14. Conversation Memory

Conversation history is maintained using
Streamlit session state.

The latest six messages are used for intent
classification and history-aware question rewriting.

Example:

User:
What is the annual fee of Premium Rewards?

Assistant:
The annual fee is $95.

User:
What is its APR?

Rewritten Question:
What is the APR of Premium Rewards?

The rewritten question is used for semantic
retrieval.

Previous assistant responses are not treated
as verified financial evidence.

## 15. Example Questions

- What is the annual fee of Premium Rewards?
- What is the APR of BankAmericard?
- Which credit cards offer cash back?
- What are the benefits of Travel Rewards?
- Compare Premium Rewards and Premium Rewards Elite.
- Which credit cards are available for students?
- What is the cash back percentage of Unlimited Cash Rewards?

## 16. Validation and Failure Handling

| Scenario | Intended Application Behaviour |
|---|---|
| Empty question | Display validation message |
| Long question | Reject input above 1000 characters |
| Sensitive information | Display privacy warning |
| Off-topic question | Restrict chatbot scope |
| Ambiguous question | Ask for clarification |
| Missing context | Return fallback response |
| Unsupported information | Avoid fabricated answers |
| Invalid API key | Display authentication error |
| API rate limit | Request user to retry later |
| Network failure | Display connection error |
| API timeout | Display timeout message |
| Invalid source URL | Reject unverified citation |
| Website access restriction | Record crawling failure |

### Missing Information Fallback

I could not find this information in the indexed
Bank of America credit card content.

### Off-Topic Response

I am CardAssist AI, and I can only assist with
Bank of America credit card-related questions.

## 17. Testing

The following components were tested during
development:

- Website content extraction
- Data preprocessing
- Product extraction
- Text chunking
- Embedding generation
- Embedding validation
- ChromaDB indexing
- Semantic retrieval
- Prompt construction
- Groq answer generation

Detailed observed results and additional test
scenarios are documented in test_log.md.

Comprehensive end-to-end regression testing
has not been separately recorded.

## 18. Security and Responsible AI

- API keys are stored using environment variables.
- Sensitive information detection is implemented.
- Website access restrictions are respected.
- Retrieved content is treated as untrusted data.
- Answers are instructed to remain grounded in context.
- Generated source URLs are validated.
- Credit card approval is not guaranteed.
- Financial values should not be fabricated.

These safeguards reduce risk but do not guarantee
complete factual accuracy or prevent every possible
prompt injection attempt.

## 19. Known Limitations

- Website access restrictions limit crawling coverage.
- Financial information is based on previously
  captured website content rather than live offers.
- Individual product URLs were not available in
  the captured rendered text.
- Product records share the captured category URL.
- Semantic retrieval may return similar but
  different credit card products.
- The similarity threshold requires further evaluation.
- Sensitive information detection is pattern-based.
- Conversation history is session-based.
- LLM responses depend on Groq Cloud availability.
- Citation validation does not independently verify
  every generated financial claim.

## 20. Future Enhancements

- Scheduled knowledge base updates
- Hybrid keyword and semantic search
- Product-specific metadata filtering
- Cross-encoder reranking
- Automated RAG evaluation
- Improved product-level source attribution
- Persistent conversation storage
- Structured financial claim validation
- Cloud deployment
- Improved monitoring and observability

## 21. Disclaimer

CardAssist AI is an educational project and is
not affiliated with Bank of America.

The application provides information based on
indexed website content and does not provide
personalized financial advice.

Users should verify current credit card terms,
fees, interest rates and promotional offers
on the official Bank of America website.

Official website:

https://www.bankofamerica.com/credit-cards/

## 22. Author

Mamidi Varun

Assignment 2 – Web Crawling and Retrieval-Augmented Generation