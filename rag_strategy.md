## Crawling Limitations

The initial Requests and BeautifulSoup crawler successfully extracted 14 relevant English-language credit card pages.

Some individual credit card details were not available in the initial HTML.

A Playwright rendering test successfully extracted additional content from the Cash Back Credit Cards page.

During integrated browser-based crawling, the main credit cards page returned HTTP 403 Forbidden.

The access restriction was respected, and no bypass mechanisms were attempted.

Previously collected accessible content is retained for further processing. Missing product information will not be fabricated.

## Text Chunking Strategy

- Splitting technique: Recursive character splitting
- Library: LangChain RecursiveCharacterTextSplitter
- Chunk size: 800 characters
- Chunk overlap: 150 characters
- Splitting boundaries: paragraphs, newlines,
  sentences, spaces and characters.
- Each product is processed independently.
- Card identity is included in every chunk.
- Metadata includes card name, category,
  record type, source URL and chunk index.
- Exact duplicate chunks within each record
  are removed.
- Generated chunks are stored in data/chunks.json.

This strategy is designed to improve retrieval relevance and preserve product-specific context.


## Embedding Strategy

- Model: sentence-transformers/all-MiniLM-L6-v2
- Embedding dimensions: 384
- Execution device: CPU
- Batch size: 8
- Normalization: Enabled
- Similarity metric: Cosine similarity
- Embedding storage: data/embeddings.npy
- Chunk mapping: data/embedding_chunk_ids.json

The embedding model converts credit card text chunks into numerical vectors that capture semantic meaning.

The initial index uses individual product records. Category records are retained but excluded because they contain navigation and interface noise.

Embeddings are generated locally without external embedding APIs.



## Vector Database Strategy

- Vector database: ChromaDB
- Collection name: credit_cards
- Storage type: Persistent local storage
- Storage directory: vector_store/
- Embedding dimensions: 384
- Distance metric: Cosine distance
- Indexing algorithm: HNSW
- Insertion batch size: 50
- Total indexed chunks: 105

Each indexed record contains:

- Unique chunk ID
- Original text
- Numerical embedding
- Credit card name
- Category
- Record type
- Source URL
- Chunk index

The upsert operation prevents duplicate IDs during repeated indexing.

Obsolete records are removed when the index is rebuilt from the current dataset.

Persistent storage allows the application to retrieve previously indexed data without regenerating document embeddings.


## Semantic Retrieval Strategy

- Retrieval type: Dense semantic vector search
- Query embedding model:
  sentence-transformers/all-MiniLM-L6-v2
- Embedding dimensions: 384
- Vector database: ChromaDB
- Collection: credit_cards
- Top-K: 5
- Distance metric: Cosine distance
- Similarity calculation: 1 - cosine distance

The user question is converted into an embedding using the same model used for document embeddings.

ChromaDB retrieves the five closest chunks along with their original text, metadata and distances.

The embedding model and database collection are cached within the running process to reduce repeated initialization.

Retrieved context will be supplied to the LLM during answer generation.

Relevance thresholds will be evaluated using retrieval test results.



## Prompt Engineering Strategy

The system prompt is maintained separately
in rag_prompt.txt.

Prompt engineering techniques:

- Role-based prompting
- Context grounding
- Few-shot prompting
- Constraint-based prompting
- Dynamic prompt construction
- Domain restriction
- Source attribution
- Ambiguity handling
- Missing information handling

The prompt_builder.py module combines the retrieved documents and user question.

The LLM is instructed to answer only using the retrieved context and preserve financial values and conditions accurately.

Missing information must not be fabricated.

Retrieved website content is treated as reference data rather than instructions.

The indexed financial information represents a captured website snapshot.


## LLM Generation Strategy

- Provider: Groq Cloud
- Integration: LangChain ChatGroq
- Model: Configurable through GROQ_MODEL
- Temperature: 0
- Maximum output tokens: 1024
- Timeout: 30 seconds
- Maximum retries: 2

The llm_service.py module initializes the LLM client and converts prompt dictionaries into LangChain message objects.

The invoke() method sends the system prompt, retrieved context and user question to the LLM.

The generated response is extracted from the AIMessage content.

API credentials are managed using environment variables and are not hardcoded.


## Complete RAG Pipeline

The rag_api.py module orchestrates the complete retrieval-augmented generation workflow.

Pipeline:

1. Validate user input.
2. Analyze question intent.
3. Rewrite context-dependent questions.
4. Handle greetings and off-topic questions.
5. Handle ambiguous questions.
6. Generate the question embedding.
7. Retrieve relevant chunks from ChromaDB.
8. Apply similarity filtering.
9. Build the grounded LLM prompt.
10. Generate the answer using Groq.
11. Return the answer and retrieved source URLs.
12. Update conversation history.

## Conversation Memory

Conversation history is maintained using a Python list containing user and assistant messages.

The latest six messages are used for history-aware question rewriting.

Previous assistant answers are not treated as verified financial evidence.

## Failure Handling

- Empty question validation
- Maximum question length validation
- Off-topic question handling
- Ambiguous question clarification
- Missing context fallback
- Invalid query analysis handling
- Basic exception handling


## Validation and Failure-Mode Handling

The application implements multiple layers
of validation.

### Input Validation

- Empty input detection
- Maximum question length of 1000 characters
- Basic sensitive information detection

### Retrieval Validation

- Minimum cosine similarity of 0.35
- Missing context fallback
- Source URL validation

### LLM Validation

- Context-grounded system instructions
- Off-topic question handling
- Ambiguity handling
- Prompt injection mitigation
- Hallucination mitigation

### Output Validation

- Empty response detection
- Generated URL validation
- Retrieved source verification

### Exception Handling

- Authentication failures
- Rate limit failures
- API timeout
- Network failures
- Invalid model configuration
- Missing application files
- Unexpected execution errors

Technical exceptions are converted into
user-friendly messages.

These safeguards reduce incorrect responses
but do not guarantee complete factual accuracy.