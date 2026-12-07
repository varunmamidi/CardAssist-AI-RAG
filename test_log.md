
# CardAssist AI – Test Log

## 1. Project Overview

- Project Name: CardAssist AI
- Frontend: Streamlit
- LLM Provider: Groq Cloud
- Framework: LangChain
- Vector Database: ChromaDB
- Embedding Model: all-MiniLM-L6-v2

## 2. Module Testing

| Test ID | Module | Actual Result | Status |
|---|---|---|---|
| TC01 | Web Crawling | Relevant credit card pages discovered | PASS |
| TC02 | Web Scraping | Website content extracted | PASS |
| TC03 | Dynamic Content Extraction | 70,885 characters extracted using Playwright | PASS |
| TC04 | Data Preprocessing | 36 cleaned records generated | PASS |
| TC05 | Product Extraction | 22 individual credit card products extracted | PASS |
| TC06 | Text Chunking | 105 product chunks generated | PASS |
| TC07 | Embedding Generation | 105 embeddings with 384 dimensions | PASS |
| TC08 | Embedding Validation | Normalization and shape validated | PASS |
| TC09 | Vector Database | 105 records stored in ChromaDB | PASS |
| TC10 | Semantic Retrieval | Relevant documents retrieved successfully | PASS |
| TC11 | Prompt Construction | System prompt and context passed to LLM | PASS |
| TC12 | Groq Integration | AI-generated response received | PASS |

## 3. Semantic Retrieval Testing

### Test Case 1: Relevant Question

Input:
What is the annual fee of the Premium Rewards credit card?

Expected Result:
Retrieve the relevant credit card information.

Actual Result:
- Correct product retrieved at rank 1.
- Cosine similarity: 0.7300
- Annual fee: $95

Status: PASS

### Test Case 2: Unrelated Question

Input:
Explain multithreading in Java.

Expected Result:
Unrelated documents should have low similarity scores.

Actual Result:
Highest cosine similarity: 0.0348

The retrieved documents had very low relevance
to the user's question.

Status: PASS

Note:
A minimum similarity threshold of 0.35 was
subsequently introduced.

## 4. RAG Answer Generation Testing

### Test Case 3: Annual Fee Information

Input:
What is the annual fee of the Premium Rewards credit card?

Expected Result:
Return the correct annual fee using retrieved context.

Actual Result:
The annual fee for the Bank of America Premium
Rewards credit card is $95.

The response also differentiated the Premium Rewards
Elite credit card, which has an annual fee of $550.

Source:
https://www.bankofamerica.com/credit-cards/cash-back-credit-cards/

Status: PASS

## 5. Failure-Mode Handling

### Test Case 4: Website Access Restriction

Scenario:
Website returned HTTP 403 Forbidden.

Actual Result:
- HTTP 403 failure was recorded.
- Previously extracted content was retained.
- Access restrictions were respected.
- No attempt was made to bypass website restrictions.

Status: PASS

## 6. Additional Functional Test Scenarios

| Test Scenario | Expected Behaviour |
|---|---|
| Empty question | Display validation message |
| Long question | Reject input exceeding 1000 characters |
| Off-topic question | Restrict response to credit card topics |
| Ambiguous question | Ask for clarification |
| Missing information | Return fallback response |
| Follow-up question | Resolve references using conversation history |
| Card comparison | Provide context-supported comparison |
| Prompt injection | Maintain grounding instructions |
| Sensitive information | Display privacy warning |
| Invalid API key | Display authentication error |
| API timeout | Display user-friendly timeout message |
| Invalid source URL | Reject unverified citation |
| Reset conversation | Clear session history |

These scenarios are supported by the implemented
application logic. Separate execution results have
not been recorded for each scenario.

## 7. Dataset Summary

| Parameter | Value |
|---|---|
| Category records | 14 |
| Individual product records | 22 |
| Total cleaned records | 36 |
| Indexed chunks | 105 |
| Chunk size | 800 characters |
| Chunk overlap | 150 characters |
| Embedding dimensions | 384 |
| Embedding shape | (105, 384) |
| Top-K retrieval | 5 |
| Minimum similarity | 0.35 |
| LLM temperature | 0 |

## 8. Known Limitations

- Financial information is based on previously
  captured website content.
- Website access restrictions limit crawling coverage.
- Individual product URLs were not available in
  the captured text.
- Similarity filtering requires further evaluation.
- Prompt injection protection is not foolproof.
- Sensitive information detection is pattern-based.
- Citation validation does not guarantee factual accuracy.
- LLM availability depends on Groq Cloud.

## 9. Conclusion

The core RAG pipeline was successfully implemented
and tested during development.

The application successfully demonstrated website
content extraction, preprocessing, chunking,
embedding generation, vector storage, semantic
retrieval and grounded LLM answer generation.

Additional features include conversation memory,
Streamlit integration, input validation, source
validation and failure-mode handling.

Comprehensive end-to-end regression testing
has not been separately recorded.