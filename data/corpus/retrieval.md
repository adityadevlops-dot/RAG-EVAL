# Retrieval

## Hybrid retrieval

This project uses hybrid retrieval, which combines two complementary search methods. BM25 is a lexical algorithm that scores documents by term frequency and inverse document frequency. It excels at exact keyword matching, such as rare technical terms, product names, and acronyms. Dense semantic search embeds text into vectors and finds documents by meaning rather than by exact words, so it handles paraphrases and synonyms well. Hybrid retrieval fuses the BM25 ranking and the dense ranking using Reciprocal Rank Fusion (RRF). In RRF, each document receives a score based on its rank in each list, which makes scores from different systems comparable without calibration. The fusion weight, called bm25_weight, controls how much the lexical ranking matters relative to the semantic ranking.

## BM25 scoring

BM25 scoring saturates term frequency so that repeating a word many times does not dominate the score. The idf component downweights words that appear in almost every document, because those words carry little information. The document length normalisation b parameter penalises long documents so that they do not win simply by containing more words. In this codebase the BM25Index class precomputes inverse document frequencies and term frequencies for every chunk. Query terms that never appear in the corpus are ignored during scoring.

## Dense embeddings

Dense embeddings map text into a high dimensional vector space where semantically similar texts are close together. This project ships with a TF-IDF embedder by default, which is deterministic, fast, and needs no downloads. If the EMBEDDING_MODEL environment variable is set and sentence-transformers is installed, a transformer model such as all-MiniLM-L6-v2 produces true dense embeddings instead. Cosine similarity between the query vector and chunk vectors gives the dense ranking. TF-IDF vectors are sparse but work surprisingly well for technical corpora with distinctive vocabulary.

## Reciprocal Rank Fusion

Reciprocal Rank Fusion merges multiple ranked lists into one. For each document, the fused score adds one divided by (k plus rank) for every list the document appears in, where k is a smoothing constant typically set to 60. Because RRF only uses ranks, a lexical score in the range of 0 to 30 and a cosine score in the range of 0 to 1 can be combined safely. The retriever in this project applies RRF to the BM25 ranking and the dense ranking of every query.

## Chunking strategy

Documents are split into heading-aware chunks of roughly 220 words with 40 words of overlap. Heading awareness means each chunk remembers the section heading it came from, which improves citations and filtering. The overlap region ensures that a sentence split across a chunk boundary still appears whole in at least one chunk. Chunks that are shorter than 20 characters are discarded because they rarely contain answerable content. Each chunk receives a stable identifier derived from its document id, position, and text hash.
