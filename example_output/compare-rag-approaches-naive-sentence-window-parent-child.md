# Compare RAG Approaches: Naive, Sentence-Window, and Parent-Child

## Goal
Compare three Retrieval-Augmented Generation (RAG) approaches—**naive chunking**, **sentence-window retrieval**, and **parent-child retrieval**—across design, retrieval quality, answer quality, latency/cost, and operational complexity, and provide practical guidance on when to use each.

## Key Findings

### Summary
- **Naive chunking** is the best baseline for simplicity, low operational burden, and fast implementation.
- **Sentence-window retrieval** is often strongest for **fine-grained factual QA** where the relevant evidence is highly local.
- **Parent-child retrieval** is often strongest for **long, structured documents** where precise matching must be combined with broader context.

### Comparison Matrix

| Approach | Retrieval unit / indexing scheme | Context reconstruction method | Best-fit use cases | Benefits | Tradeoffs | Complexity | Storage / index overhead | Latency / cost | Failure modes | Practical starting settings |
|---|---|---|---|---|---|---|---|---|---|---|
| **Naive chunking** | Fixed-size or recursive chunks embedded directly | None beyond overlap | Baselines, short docs, homogeneous text, prototypes | Simple, cheap, easy to debug, widely supported | Chunk boundaries can split facts; large chunks dilute meaning; small chunks lose context | Low | Low–Medium | Usually lowest query complexity; prompt cost depends on chunk size/top-k | Boundary fragmentation, duplicate overlap, missed context | Start around **512 tokens** with **10–25% overlap**; prefer recursive/sentence-aware splitting |
| **Sentence-window** | Sentence-level indexing | Retrieve sentence, then expand to nearby sentences | Pinpoint factual QA, prose-heavy corpora, local context tasks | Fine-grained retrieval with better local grounding | More vectors, sentence splitting quality matters, weaker for tables/code or broad context | Medium | Medium–High | More retrieval bookkeeping; still moderate prompt cost if windows are compact | Wrong sentence hit, window too narrow/wide, overlapping windows | Index **1 sentence** at a time; reconstruct **±1 to ±3 sentences**; deduplicate overlaps |
| **Parent-child** | Search small child chunks, return larger parent chunk/section/doc | Map child hits to parent context | Long manuals, policy docs, technical docs, section-level reasoning | Good balance of precise search and richer context | More ingestion/query complexity; parent too large can bloat prompts and reduce quality | Medium–High | Medium–High | Extra child search + parent fetch; prompt cost can rise quickly | Overly broad parent, stale child-parent links, noisy parents | Start with **child 200–400 tokens** and **parent 800–2,000 tokens** or section-level parents; collapse to **2–5 parents** |

## Evidence / Sources

### 1) Naive chunking
- Microsoft Learn recommends chunking for vector search/RAG and suggests a starting point around **512 tokens with 25% overlap**.
- Azure also explains why chunking improves retrieval over indexing whole documents that contain multiple topics.
- Redis describes fixed-size chunking as simple but prone to semantic boundary problems.

### 2) Sentence-window retrieval
- LlamaIndex documents the sentence-window pattern: retrieve fine-grained sentence nodes, then replace them with surrounding sentence context before synthesis.
- A practical notebook example reported improvements in answer relevance and groundedness versus a naive baseline, but this should be treated as **illustrative rather than broadly generalizable**, since it is not a peer-reviewed benchmark.

### 3) Parent-child retrieval
- LangChain documents `ParentDocumentRetriever` as a pattern for indexing small chunks while returning larger parent context.
- Azure documents a related parent-child indexing approach and notes the tradeoffs in maintaining parent/child relationships.

### Sources
1. Microsoft Learn — **Chunk large documents for vector search solutions in Azure AI Search**  
   https://learn.microsoft.com/en-us/azure/search/vector-search-how-to-chunk-documents
2. Microsoft Learn — **Define index projections in Azure AI Search**  
   https://learn.microsoft.com/en-us/azure/search/search-how-to-define-index-projections
3. LangChain reference — **ParentDocumentRetriever**  
   https://reference.langchain.com/python/langchain-classic/retrievers/parent_document_retriever
4. LlamaIndex docs — **Metadata Replacement / Sentence Window retrieval pattern**  
   http://docs.llamaindex.ai/en/v0.10.20/examples/node_postprocessor/MetadataReplacementDemo.html
5. Grayson Adkins — **Sentence-window retrieval notebook**  
   https://www.graysonadkins.com/html/notebooks/rag/sentence-window-retrieval.html
6. Redis blog — **Chunking for RAG: Strategies, tradeoffs & common mistakes**  
   https://redis.io/blog/chunking-strategy-rag-pipelines/

## Limitations
- Much of the evidence comes from **framework and vendor documentation**, which is strong for implementation details but not independent proof of comparative superiority.
- The sentence-window quantitative improvement cited comes from a notebook/blog-style example, so it should be treated as **anecdotal/illustrative**.
- Parameter defaults are **heuristics**, not universal best practices; optimal settings depend on corpus structure, embedding model, query style, and context budget.
- Comparative results can change significantly if rerankers, hybrid search, or metadata filtering are added.

## Recommendation
- Use **naive chunking** if you need the fastest, simplest baseline and your documents are relatively short or uniform.
- Use **sentence-window retrieval** if your workload is dominated by precise factual questions where the answer is usually contained within a sentence and its immediate neighbors.
- Use **parent-child retrieval** if your corpus consists of long, structured documents and users need answers that require broader section-level context.

### Practical decision rule
- Start with **naive chunking** as a baseline.
- Move to **sentence-window** if failures are mostly due to missing nearby local context.
- Move to **parent-child** if failures are mostly due to answers requiring more than one chunk or a full section to interpret correctly.

### Evaluation guidance
For a fair comparison, keep the **embedding model, LLM, corpus, query set, and top-k budget constant**, and measure both:
- **Retrieval metrics**: Recall@k, Precision@k, MRR/nDCG, context precision/recall, boundary sensitivity
- **Generation metrics**: correctness, groundedness, completeness, citation accuracy, prompt-token cost
