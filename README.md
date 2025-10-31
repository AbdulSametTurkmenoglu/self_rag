# Self-Correcting RAG (Reflection RAG) Project

An advanced RAG (Retrieval-Augmented Generation) pipeline that implements "self-correction" or "reflection" steps. The system not only answers questions but also critically evaluates its initial response, identifies gaps and errors (Reflection), and uses this critique to generate a more accurate and complete final answer (Revision).

##  Architecture: Generate → Reflect → Revise

This project uses a 4-step process to reduce hallucinations and incomplete information in RAG systems:

1. **Retrieve**: Finds relevant documents using LlamaIndex/FAISS
2. **Generate**: Creates an "Initial Answer" using the retrieved context
3. **Reflect**: A separate LLM call critically analyzes the "Initial Answer" for missing information, inconsistencies, and incorrect inferences
4. **Revise**: A final LLM call uses the original context, "Initial Answer", and "Critique" to produce a higher-quality final response

##  Technology Stack

- **LLM (Generation & Reflection)**: Anthropic Claude 3.5 Sonnet (configurable in `src/config.py`)
- **Embedding Model**: Ollama (nomic-embed-text)
- **Vector Database**: FAISS
- **Orchestration**: LlamaIndex
- **Dataset**: 42K Turkish News Articles

##  Prerequisites

- **Ollama**: Required for `nomic-embed-text` embedding model
- **Anthropic API Key**: Required for Claude 3.5 Sonnet
- Python 3.8+

##  Installation

**Install Ollama embedding model:**
```bash
ollama pull nomic-embed-text
```

**Clone and setup:**
```bash
# Clone the repository
git clone https://github.com/AbdulSametTurkmenoglu/self_rag.git
cd kendi_kendini_duzelten_rag

# Add your data
# Copy all .txt files from 42bin_haber/news to data/veri/42bin_haber/news/

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .\.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
# Verify OLLAMA_BASE_URL is correct
```

##  Usage

This project is not an API server. Test the core RAG logic using the test script:
```bash
python run_test.py
```

The script will:
- Create or load an index in the `storage/` directory
- Process queries from the `test_queries` list sequentially

### Sample Output

You'll see the 4-phase process for each question in the terminal:
```
================================================================================
 QUESTION: What are the recent developments in Turkey's economy?
================================================================================
[1/4] Retrieving documents...
[2/4] Generating initial answer...
[3/4] Reflecting on answer (Reflection)...
[4/4] Generating final answer (Revision)...

--- INITIAL ANSWER ---
Turkey's economy has... (Quick but potentially incomplete answer)

--- CRITIQUE AND EVALUATION ---
- The answer did not mention inflation rates.
- Interest rate decisions were not addressed.
- Date information is missing.

--- FINAL REVISED ANSWER ---
(More detailed and accurate answer taking critiques into account)
================================================================================
```

##  How It Works

1. **Document Retrieval**: Relevant documents are fetched from FAISS vector database
2. **Initial Generation**: First answer is generated using retrieved context
3. **Reflection Phase**: LLM critically evaluates the initial answer for:
   - Missing information
   - Factual inconsistencies
   - Incorrect inferences
   - Logical gaps
4. **Revision Phase**: Final answer is generated incorporating the critique

##  Benefits

- **Reduced Hallucinations**: Self-evaluation catches unsupported claims
- **More Complete Answers**: Identifies and fills information gaps
- **Improved Accuracy**: Corrects errors through reflection
- **Better Quality**: Iterative refinement produces superior responses
- **Transparency**: Shows the improvement process from initial to final answer

