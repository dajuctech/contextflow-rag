# Product Requirements Document (PRD)

# ContextFlow RAG

## Unified Hybrid Retrieval-Augmented Generation Application

---

## 1. Document Information

| Item | Description |
|---|---|
| Product name | ContextFlow RAG |
| Project number | Project 1 |
| Project folder | contextflow-rag |
| Document type | Product Requirements Document |
| Version | 1.0 |
| Product category | Generative AI and Intelligent Knowledge Retrieval |
| Development approach | Beginner to advanced |
| Programming language | Python 3.12 |
| Dependency management | uv |
| Primary database | TiDB Cloud Starter |
| AI model provider | Amazon Bedrock |
| Backend framework | FastAPI |
| Frontend framework | Streamlit |
| Parent product | ContextFlow Platform |
| Business case | TechMart Intelligent Knowledge Assistant |
| Project status | Proposed development |

---

## 2. Executive Summary

ContextFlow RAG is an intelligent knowledge retrieval and question-answering application designed to retrieve relevant information from structured and unstructured data sources and generate accurate, evidence-based responses using large language models.

The application combines relational databases, vector embeddings, semantic search, keyword search, full-text search, hybrid retrieval, context engineering and Retrieval-Augmented Generation (RAG).

The primary objective is to demonstrate how TiDB can serve as a unified data platform for AI applications by storing relational records, document content, embeddings, metadata and application information within a single database.

The project follows the AWS and TiDB workshop titled:

**Use TiDB as a Unified Storage for AI Apps (Amazon Bedrock).**

It extends the workshop into a complete software engineering and AI engineering project, covering data ingestion, database engineering, retrieval systems, AI development, backend development, frontend development, cybersecurity, evaluation, deployment and monitoring.

ContextFlow RAG will initially operate as an independent application before becoming the knowledge retrieval engine of ContextFlow Agent and ContextFlow Platform.

---

## 3. Background and Problem Statement

### 3.1 Limitations of traditional large language models

Large language models can generate human-readable responses but may not have access to an organisation's private, current or specialised information.

For example, a general-purpose AI model may not know:

- A company's refund policy.
- Current product prices.
- Product availability.
- Internal procedures.
- Employee guidelines.
- Customer-support documentation.
- Recently updated information.

Without access to reliable information, the model may produce incorrect, outdated or unsupported responses.

This problem is commonly addressed using Retrieval-Augmented Generation.

### 3.2 What is Retrieval-Augmented Generation?

Retrieval-Augmented Generation is an AI technique that retrieves relevant information from an external knowledge source before generating an answer.

Instead of relying entirely on the knowledge learned during model training, a RAG application supplies relevant evidence to the model.

A typical RAG workflow consists of:

1. Receiving a user question.
2. Searching an external knowledge base.
3. Retrieving relevant information.
4. Preparing the retrieved information as context.
5. Sending the question and context to a language model.
6. Generating an evidence-based response.
7. Returning the answer with its sources.

### 3.3 Traditional database architecture

Traditional AI applications may use several independent databases.

| Technology | Responsibility |
|---|---|
| MySQL | Relational and structured business data |
| Milvus | Vector embeddings and semantic search |
| Elasticsearch | Keyword and full-text search |
| ETL pipelines | Synchronisation between systems |
| Application backend | Business logic and orchestration |
| Large language model | Answer generation |

Although this architecture can provide powerful retrieval capabilities, it introduces additional engineering and operational complexity.

### 3.4 Challenges with multiple databases

Common challenges include:

- Maintaining multiple database connections.
- Synchronising documents and embeddings.
- Managing duplicated information.
- Handling failed or incomplete writes.
- Maintaining consistent updates and deletions.
- Increased infrastructure costs.
- Additional monitoring requirements.
- Complex backup and recovery processes.
- Increased deployment complexity.
- Stale retrieval results.

For example, updating a product description in MySQL without updating its vector representation in Milvus may cause the application to retrieve outdated information.

ContextFlow RAG will investigate how a unified TiDB architecture can reduce these problems.

---

## 4. Proposed Solution

ContextFlow RAG will provide a unified knowledge retrieval platform that combines:

- Relational SQL queries.
- Document storage.
- Metadata filtering.
- Vector embeddings.
- Vector indexing.
- Semantic search.
- Keyword search.
- Full-text search.
- Hybrid search.
- Reciprocal Rank Fusion.
- Context engineering.
- AI answer generation.
- Source citations.
- Retrieval evaluation.

TiDB will serve as the authoritative data layer for structured business information, searchable document content, embeddings and associated metadata.

Amazon Bedrock will provide access to foundation models for answer generation.

The application will also support local embedding models, enabling learners to understand embedding generation before progressing to managed cloud-based embedding services.

---

## 5. Product Vision

To develop a reliable, secure, scalable and reusable knowledge retrieval engine that enables individuals and organisations to transform structured and unstructured information into intelligent, evidence-based AI applications.

ContextFlow RAG will become the foundational knowledge retrieval component of ContextFlow Platform.

---

## 6. Product Objectives

### 6.1 Primary objectives

- Build a complete Retrieval-Augmented Generation application.
- Understand traditional and unified AI database architectures.
- Store structured and unstructured information within TiDB.
- Implement semantic, keyword and full-text retrieval.
- Combine retrieval methods using hybrid search.
- Implement Reciprocal Rank Fusion.
- Generate grounded AI answers with citations.
- Manage documents and their associated embeddings.
- Evaluate retrieval and answer quality.
- Enforce document-level access permissions.
- Provide reusable APIs for other ContextFlow applications.
- Implement a complete software development and AI development lifecycle.

### 6.2 Learning objectives

The project should enable learners to understand:

| Domain | Learning outcomes |
|---|---|
| Python development | Packages, functions, classes, typing and error handling |
| SQL | Queries, joins, filtering, indexing and transactions |
| Database engineering | Relational, vector and full-text database capabilities |
| Data engineering | Ingestion, validation, transformation and data quality |
| AI engineering | Embeddings, language models and RAG |
| Search engineering | Keyword, semantic and hybrid retrieval |
| Context engineering | Context selection, formatting and token budgeting |
| Backend development | FastAPI and REST APIs |
| Frontend development | Streamlit and application usability |
| System design | Modular architecture and service boundaries |
| Cybersecurity | Cloud, data, application and AI security |
| AI evaluation | Retrieval quality and answer groundedness |
| DevOps | Docker, CI/CD and deployment |
| Cloud engineering | AWS, TiDB Cloud and Amazon Bedrock |
| Observability | Logging, metrics, monitoring and troubleshooting |

---

## 7. Relationship with Other ContextFlow Projects

| Project | Responsibility |
|---|---|
| ContextFlow RAG | Knowledge retrieval and evidence-based generation |
| ContextFlow Memory | Persistent memory and context recall |
| ContextFlow Agent | Intelligent decision-making and authorised actions |
| ContextFlow Platform | Unified management and integration of AI capabilities |

ContextFlow RAG will provide knowledge retrieval capabilities to ContextFlow Agent through reusable Python interfaces or authenticated REST APIs.

ContextFlow Memory will independently manage user preferences, historical interactions and persistent agent memory.

ContextFlow Platform will integrate the three components into a unified application.

ContextFlow RAG must not duplicate the advanced persistent memory or agent orchestration responsibilities of the other projects.

---

## 8. Target Users

| User | Description |
|---|---|
| Customers | Ask questions about products and company policies |
| Customer-support teams | Retrieve reliable information quickly |
| Employees | Search authorised internal documentation |
| Knowledge managers | Upload and manage documents |
| AI engineers | Develop and evaluate retrieval pipelines |
| Data engineers | Manage data ingestion and storage |
| Administrators | Manage access, configuration and monitoring |
| Researchers | Compare retrieval techniques and database architectures |

---

## 9. Business Use Case

### 9.1 Fictional company: TechMart

TechMart is an electronics retailer that sells:

- Laptops.
- Mobile phones.
- Monitors.
- Computer accessories.
- Storage devices.
- Consumer electronics.

The company maintains information across several data sources, including product records, product manuals, policies, frequently asked questions and customer-support documents.

Customers and employees often need to search multiple sources before obtaining relevant information.

ContextFlow RAG will provide a unified intelligent knowledge assistant.

### 9.2 Example questions

Customers should be able to ask:

- What is TechMart's refund policy?
- Which laptops have at least 16 GB of RAM?
- How long does delivery take?
- What is the warranty period for a particular product?
- How can I return a damaged product?
- Which laptops cost less than £1,000?
- What is the difference between two products?
- Does TechMart provide international shipping?

Employees should be able to retrieve authorised internal information.

The application must prevent ordinary customers from accessing staff-only documents.

### 9.3 Workshop reproduction scenario

Before implementing the full TechMart application, learners should reproduce the workshop using its employee dataset.

This will demonstrate:

- Basic language model question-answering.
- Relational database retrieval.
- Vector retrieval.
- Full-text retrieval.
- Traditional multi-database architecture.
- Unified TiDB architecture.
- Hybrid search.
- Evidence-based answer generation.

The TechMart application will then extend these concepts into a practical portfolio project.

---

## 10. Product Scope

### 10.1 Minimum Viable Product (MVP)

The MVP must include:

- Secure TiDB connectivity.
- Relational database schema.
- Synthetic business datasets.
- Document ingestion.
- Text extraction and cleaning.
- Document chunking.
- Embedding generation.
- Relational retrieval.
- Keyword search.
- Full-text search.
- Vector search.
- Hybrid search.
- Reciprocal Rank Fusion.
- Metadata and permission filtering.
- Context assembly.
- Amazon Bedrock integration.
- Evidence-based answers.
- Source citations.
- FastAPI backend.
- Streamlit frontend.
- Basic authentication and authorisation.
- Automated functional and security tests.
- Retrieval evaluation.

### 10.2 Advanced scope

Advanced development may include:

- Automatic embedding generation in TiDB.
- Amazon Titan embedding comparison.
- Advanced document parsing.
- Semantic chunking.
- Query rewriting.
- Query decomposition.
- Reranking.
- Approximate nearest neighbour search experiments.
- Background ingestion workers.
- Document versioning.
- Multi-tenant knowledge bases.
- Advanced evaluation dashboards.
- Traditional architecture benchmarking.
- AWS deployment.
- Infrastructure as Code.
- CI/CD pipelines.
- Production monitoring.
- Backup and recovery procedures.

### 10.3 Out of scope

The initial project will not include:

- Autonomous AI agents.
- Real financial transactions.
- Refund execution.
- Unrestricted model-generated SQL.
- Advanced persistent user memory.
- Multi-agent orchestration.
- Foundation model training.
- Model fine-tuning.
- Full ContextFlow Platform functionality.

These responsibilities belong to subsequent projects or future extensions.

---

## 11. High-Level System Architecture

### 11.1 Traditional architecture

    Source Documents and Business Data
                  |
                  v
          Ingestion Pipeline
                  |
        +---------+---------+
        |         |         |
        v         v         v
      MySQL     Milvus   Elasticsearch
        |         |         |
        +---------+---------+
                  |
                  v
          Hybrid Retrieval
                  |
                  v
          Context Assembly
                  |
                  v
           Amazon Bedrock
                  |
                  v
           Generated Answer

### 11.2 Unified TiDB architecture

    Source Documents and Business Data
                  |
                  v
          Ingestion Pipeline
                  |
                  v
              TiDB Cloud
                  |
      +-----------+-----------+
      |           |           |
      v           v           v
     SQL        Vector     Full-Text
    Search      Search       Search
      |           |           |
      +-----------+-----------+
                  |
                  v
        Reciprocal Rank Fusion
                  |
                  v
          Context Engineering
                  |
                  v
           Amazon Bedrock
                  |
                  v
       Validated Answer + Citations

### 11.3 Full application architecture

    User
      |
      v
    Streamlit Frontend
      |
      v
    FastAPI Backend
      |
      v
    Authentication and Authorisation
      |
      v
    RAG Orchestrator
      |
      +-- Document Service
      +-- Ingestion Service
      +-- Embedding Service
      +-- Retrieval Service
      +-- Context Engineering Service
      +-- Generation Service
      +-- Evaluation Service
      |
      +-- TiDB Cloud
      +-- Amazon Bedrock
      +-- Local / Cloud Embedding Models

### 11.4 Architecture principles

- Start with a modular monolith.
- Separate business logic from database access.
- Keep the frontend independent of direct database access.
- Use reusable Python modules.
- Use documented interfaces between components.
- Apply authentication and authorisation consistently.
- Maintain reproducible model and database configuration.
- Introduce distributed infrastructure only when justified.
- Avoid unnecessary architectural complexity during early learning stages.

---

## 12. Technology Stack

| Layer | Technology | Responsibility |
|---|---|---|
| Programming language | Python 3.12 | Application development |
| Package management | uv | Dependencies and virtual environments |
| Database | TiDB Cloud Starter | Unified data infrastructure |
| Traditional relational database | MySQL | Architecture comparison |
| Traditional vector database | Milvus | Architecture comparison |
| Traditional search engine | Elasticsearch | Architecture comparison |
| Database ORM | SQLAlchemy | Database connectivity and transactions |
| Database driver | MySQL Connector/Python | TiDB communication |
| Database migrations | Alembic | Schema management |
| Local embeddings | Sentence Transformers | Vector generation |
| Initial embedding model | all-MiniLM-L6-v2 | Local semantic embeddings |
| Cloud embeddings | Amazon Titan Text Embeddings v2 | Cloud embedding comparison |
| Vector indexing | HNSW | Approximate vector retrieval |
| Full-text search | TiDB full-text search | Keyword relevance |
| Hybrid ranking | Reciprocal Rank Fusion | Ranking combination |
| LLM provider | Amazon Bedrock | Answer generation |
| AWS SDK | boto3 | AWS service integration |
| Data validation | Pydantic | Typed application schemas |
| PDF parsing | PyMuPDF or pypdf | PDF text extraction |
| Backend | FastAPI | REST API |
| Frontend | Streamlit | User interface |
| Authentication | Local demo identity, then Amazon Cognito | Verified identity |
| Testing | pytest | Automated testing |
| Code quality | Ruff and mypy | Linting and type checking |
| Containerisation | Docker | Application packaging |
| Local orchestration | Docker Compose | Multi-service development |
| CI/CD | GitHub Actions | Automated workflows |
| Cloud storage | Amazon S3 | Optional raw document storage |
| Cloud deployment | Amazon ECS/Fargate | Advanced application hosting |
| Infrastructure | Terraform | Infrastructure as Code |
| Monitoring | OpenTelemetry and CloudWatch | Observability |

### 12.1 Initial embedding configuration

| Configuration | Value |
|---|---|
| Model | sentence-transformers/all-MiniLM-L6-v2 |
| Vector dimensions | 384 |
| Model location | Local |
| Primary distance metric | Cosine distance |
| Vector index | HNSW, where supported |
| Fusion algorithm | Reciprocal Rank Fusion |
| RRF constant | 60 |
| Initial final Top-K | 5 |

### 12.2 Advanced embedding configuration

Amazon Titan Text Embeddings v2 may be introduced after the local embedding pipeline works.

A separate 1,024-dimensional embedding configuration will be used for the initial Titan comparison.

The system must not mix incompatible embedding models or vector dimensions within the same search index.

A change of embedding model requires a controlled re-embedding process.

---

## 13. Functional Requirements

### FR-001: Database management

The system must:

- Establish a secure TiDB connection.
- Support relational database operations.
- Create and manage database schemas.
- Use version-controlled migrations.
- Implement connection pooling.
- Support database transactions.
- Apply appropriate indexes and constraints.

### FR-002: Structured data management

The application must support structured business records, including:

- Products.
- Product categories.
- Prices.
- Stock availability.
- Product specifications.
- Warranty information.

Structured information must remain in authoritative relational tables.

The application should use exact SQL filters for numerical and structured conditions.

For example, a question asking for laptops under £1,000 with 16 GB RAM should use structured filtering rather than relying exclusively on vector similarity.

### FR-003: Document management

The system must allow authorised users to:

- Upload documents.
- View documents.
- Search documents.
- Organise documents into knowledge bases.
- Inspect document metadata.
- Update documents.
- Delete documents.
- Review ingestion status.

### FR-004: Supported document formats

The application must support:

- PDF.
- TXT.
- CSV.
- JSON.
- Markdown.

Unsupported, malformed or excessively large files must produce controlled validation errors.

### FR-005: Data ingestion

The ingestion pipeline must:

1. Receive the source file.
2. Validate its format and size.
3. Calculate a content hash.
4. Detect duplicate submissions.
5. Extract text.
6. Clean and normalise content.
7. Split text into chunks.
8. Generate embeddings.
9. Store content and metadata.
10. Update ingestion status.

The system must support bounded retries and explicit failure reporting.

### FR-006: Document parsing

The application must extract information from supported document formats while retaining relevant source references.

Examples include:

- PDF page number.
- Markdown heading.
- CSV row.
- JSON record.
- Source file identifier.

Scanned PDFs requiring OCR should be treated as a separate advanced feature rather than silently producing empty documents.

### FR-007: Text preprocessing

The system must support:

- Removing unnecessary whitespace.
- Normalising text.
- Preserving meaningful punctuation.
- Removing invalid or empty content.
- Preserving document structure where possible.
- Identifying extraction failures.

### FR-008: Document chunking

The system must divide large documents into smaller, retrievable sections.

Initial strategies:

- Fixed-size chunking.
- Sliding-window overlap.
- Paragraph-based chunking.

Advanced strategies:

- Semantic chunking.
- Heading-aware chunking.
- Structure-aware chunking.
- Parent-child retrieval.

Chunking configurations must be versioned and evaluated.

### FR-009: Embedding generation

The application must convert document chunks into numerical vectors.

Requirements:

- Consistent embedding model.
- Validated vector dimensions.
- Batch embedding generation.
- Model revision tracking.
- Embedding failure handling.
- Re-embedding support.
- Compatible query embeddings.

### FR-010: Automatic embedding generation

Where supported, the advanced application should evaluate native TiDB automatic embeddings.

The experiment should compare:

- Application-generated local embeddings.
- Managed cloud embeddings.
- Database-managed automatic embeddings.

The chosen implementation must document its cost, limitations and compatibility.

### FR-011: Relational search

The application must support structured SQL retrieval.

Example questions:

- Which products cost less than £500?
- Which laptops have 32 GB of RAM?
- Which products are currently in stock?

Exact numerical and categorical conditions must be handled through validated SQL queries.

### FR-012: Keyword search

The application must support simple keyword matching.

This provides an understandable baseline before introducing full-text relevance ranking.

### FR-013: Full-text search

The system must support native full-text retrieval where available in the selected TiDB environment.

The implementation should demonstrate:

- Tokenisation.
- Full-text indexing.
- Lexical relevance.
- BM25 ranking concepts.
- Exact terminology retrieval.
- Ranked search results.

Simple SQL keyword matching must not be misrepresented as native full-text search.

### FR-014: Vector search

The system must support meaning-based retrieval using vector embeddings.

Example:

Document:

> Customers may return eligible products within 30 days.

Question:

> How much time do I have to send back an unwanted item?

The system should retrieve the relevant return-policy passage even when the question uses different words.

The application should compare cosine distance and other supported similarity metrics.

### FR-015: Hybrid search

The system must combine semantic and full-text retrieval.

Workflow:

1. Receive the user query.
2. Generate the query embedding.
3. Retrieve vector candidates.
4. Retrieve full-text candidates.
5. Apply permission and metadata filters within both searches.
6. Assign candidate rankings.
7. Combine rankings.
8. Remove duplicates.
9. Return the highest-ranked eligible results.

### FR-016: Reciprocal Rank Fusion

The system must use Reciprocal Rank Fusion as its initial hybrid ranking technique.

For each result:

    RRF score = sum of 1 / (k + rank)

The initial value of k is 60.

RRF combines ranking positions rather than directly adding incompatible vector distance and keyword relevance scores.

### FR-017: Metadata filtering

The system must support search filters such as:

- Knowledge base.
- Document category.
- Document format.
- Product category.
- Language.
- Creation date.
- Document status.
- Access permissions.

### FR-018: Query rewriting

The advanced application should support rewriting unclear or conversational queries into effective retrieval queries.

Rewriting must preserve the user's original meaning and must not invent facts.

### FR-019: Reranking

The advanced application should support reranking candidate results to improve relevance.

The effectiveness of reranking must be evaluated against the baseline hybrid retrieval pipeline.

### FR-020: Context engineering

The system must prepare retrieved information before submitting it to the language model.

Context preparation must include:

- Relevant passage selection.
- Duplicate removal.
- Source preservation.
- Structured business facts.
- Token budgeting.
- Context ordering.
- Access permission enforcement.
- Separation of untrusted document text from trusted application instructions.

### FR-021: Amazon Bedrock integration

The application must:

- Connect to Amazon Bedrock using authorised AWS credentials.
- Use a configured, available generation model.
- Submit structured prompts and retrieved context.
- Handle timeouts and service errors.
- Record permitted token-usage information.
- Support configurable generation parameters.

### FR-022: Evidence-based answer generation

The system must generate responses based on retrieved evidence.

The answer-generation component must:

- Address the user question.
- Use relevant retrieved information.
- Avoid unsupported claims.
- Include valid source citations.
- Identify missing information.
- Abstain when reliable supporting evidence is unavailable.

### FR-023: Citation management

Every cited document reference must correspond to evidence actually supplied to the model.

A citation should include appropriate information such as:

- Document identifier.
- Document title.
- Chunk identifier.
- Page number or source location.
- Retrieved passage.

The application must reject invented or invalid citation identifiers.

### FR-024: Conversation history

The application must support basic conversation sessions and recent-message history.

This enables conversational question-answering.

Advanced long-term memory extraction, consolidation and persistent agent memory will be handled by ContextFlow Memory.

### FR-025: Document updates

When a document changes, the system must:

- Create or identify the new document version.
- Process the updated content.
- Generate compatible embeddings.
- Activate the valid new version.
- Exclude superseded content from ordinary retrieval.
- Record relevant lifecycle events.

### FR-026: Document deletion

Authorised deletion must account for:

- Document metadata.
- Searchable chunks.
- Embeddings.
- Raw files where applicable.
- Cached search results.
- Associated permissions.

Retention and backup limitations must be documented.

### FR-027: User feedback

The application should allow users to submit feedback about generated answers.

Examples:

- Helpful answer.
- Incorrect answer.
- Missing information.
- Incorrect citation.
- Irrelevant retrieval.

Feedback should support future evaluation and improvement.

### FR-028: Evaluation

The system must evaluate:

- Document ingestion quality.
- Embedding compatibility.
- Retrieval relevance.
- Hybrid search effectiveness.
- Answer correctness.
- Answer groundedness.
- Citation accuracy.
- Unsupported-question handling.
- Performance.
- Security and isolation.

### FR-029: Monitoring and auditing

The application must record appropriately redacted information about:

- Ingestion jobs.
- Retrieval requests.
- Model requests.
- Errors.
- Document updates.
- Document deletions.
- Permission denials.
- Evaluation runs.
- Application performance.

### FR-030: Integration with ContextFlow Agent

The application must provide a reusable, authenticated retrieval API.

ContextFlow Agent should be able to retrieve relevant customer-facing knowledge without receiving unrestricted access to the database or administrative functions.

---

## 14. Data Ingestion Pipeline

The document ingestion process will follow this architecture:

    Document Upload
          |
          v
    File Validation
          |
          v
    Duplicate Detection
          |
          v
    Text Extraction
          |
          v
    Text Cleaning
          |
          v
    Chunking
          |
          v
    Metadata Generation
          |
          v
    Embedding Generation
          |
          v
    TiDB Storage
          |
          v
    Indexing and Validation
          |
          v
    Document Ready for Retrieval

### 14.1 Ingestion status

| Status | Meaning |
|---|---|
| pending | Document registered |
| processing | Document ingestion in progress |
| embedding | Embedding generation in progress |
| ready | Document available for retrieval |
| failed | Ingestion failed |
| superseded | Replaced by a newer version |
| deleting | Removal in progress |

Only eligible, active and ready documents should be returned by the retrieval system.

### 14.2 Data quality requirements

The ingestion pipeline must check:

- File format.
- File size.
- Required fields.
- Empty documents.
- Duplicate records.
- Missing metadata.
- Invalid embeddings.
- Embedding dimensions.
- Chunk integrity.
- Source lineage.

---

## 15. Database Design

### 15.1 Database name

    contextflow

Development, testing and production environments should use appropriately isolated databases or instances.

### 15.2 Proposed core database tables

| Table | Responsibility |
|---|---|
| users | Verified application users |
| roles | User roles |
| knowledge_bases | Document collections |
| documents | Document metadata and lifecycle |
| document_chunks | Searchable content and embeddings |
| document_permissions | Resource-level access rules |
| products | Structured product information |
| conversations | Conversation sessions |
| messages | Conversation messages |
| ingestion_jobs | Ingestion processing status |
| retrieval_logs | Retrieval execution information |
| generation_logs | Language model execution information |
| evaluation_runs | Evaluation configurations and summaries |
| evaluation_results | Individual evaluation outcomes |

Additional tables, such as user feedback and audit records, may be introduced through migrations.

### 15.3 Document table

| Field | Description |
|---|---|
| id | Unique document identifier |
| knowledge_base_id | Parent knowledge base |
| title | Document title |
| filename | Original filename |
| file_type | Document format |
| source_uri | Source reference |
| category | Document category |
| content_hash | Duplicate detection |
| version | Document version |
| status | Ingestion or lifecycle status |
| created_at | Creation timestamp |
| updated_at | Modification timestamp |

### 15.4 Document chunks table

| Field | Description |
|---|---|
| id | Unique chunk identifier |
| document_id | Parent document |
| chunk_index | Position in the document |
| content | Searchable text |
| embedding | Vector representation |
| page_number | Source page, where applicable |
| token_count | Estimated context size |
| embedding_model | Model identifier |
| embedding_revision | Model revision |
| created_at | Creation timestamp |

The database implementation must include appropriate metadata, ownership boundaries, constraints and model compatibility information.

### 15.5 Products table

| Field | Description |
|---|---|
| id | Product identifier |
| sku | Unique stock-keeping unit |
| name | Product name |
| category | Product category |
| brand | Product brand |
| description | Product description |
| price | Current product price |
| stock_quantity | Current stock availability |
| ram_gb | RAM specification |
| storage_gb | Storage specification |
| warranty_months | Warranty duration |
| updated_at | Last update |

### 15.6 Database engineering requirements

- Primary keys.
- Appropriate foreign-key constraints.
- Uniqueness constraints.
- Relational indexes.
- Vector indexes.
- Full-text indexes.
- Metadata indexes.
- Parameterised SQL.
- Transaction management.
- Secure connection pooling.
- Version-controlled schema migrations.

---

## 16. Sample Datasets

All initial datasets should contain synthetic or appropriately authorised information.

### 16.1 Workshop employee dataset

The workshop employee dataset will be used to reproduce the foundational exercises involving structured and unstructured retrieval.

### 16.2 TechMart product dataset

Illustrative product fixtures:

| Product ID | Product | RAM | Price |
|---|---|---:|---:|
| P001 | Dell Inspiron Laptop | 16 GB | £899 |
| P002 | Lenovo ThinkPad Laptop | 32 GB | £1,299 |
| P003 | HP Pavilion Laptop | 16 GB | £749 |
| P004 | Samsung Galaxy Smartphone | 8 GB | £699 |

These values are fictional learning fixtures, not current retail prices.

### 16.3 Knowledge document dataset

| Document ID | Document |
|---|---|
| DOC001 | Refund and Return Policy |
| DOC002 | Warranty Policy |
| DOC003 | Delivery and Shipping Policy |
| DOC004 | Payment Information |
| DOC005 | Frequently Asked Questions |
| DOC006 | Product Information |
| DOC007 | Laptop Buying Guide |
| DOC008 | Technical Support Guide |
| DOC009 | Customer Support Procedures |
| DOC010 | Internal Staff Policy |

The internal staff document will be used to verify permission enforcement.

### 16.4 Advanced datasets

Additional datasets may include:

- Product manuals.
- Customer-support transcripts.
- Technical troubleshooting documents.
- Multilingual documents.
- Structured CSV records.
- JSON product data.
- Evaluation questions.
- Permission-isolation test fixtures.

---

## 17. Retrieval Strategies

### 17.1 Relational retrieval

Used for precise structured conditions.

Example:

> Find laptops with 16 GB RAM and a price below £1,000.

### 17.2 Keyword retrieval

Used for simple word or phrase matching.

Example:

> Refund policy.

### 17.3 Full-text retrieval

Used for ranked lexical relevance.

Example:

> Damaged product return procedure.

### 17.4 Semantic retrieval

Used for meaning-based matching.

Example:

> What happens if my laptop stops working shortly after purchase?

### 17.5 Hybrid retrieval

Combines semantic and full-text retrieval.

### 17.6 Structured and unstructured retrieval

The application must support questions requiring both relational facts and document evidence.

Example:

> Find a laptop under £1,000 and explain its return policy.

The product selection comes from relational data.

The return-policy explanation comes from authorised document retrieval.

The application combines both sources into the final answer.

---

## 18. Context Engineering

Context engineering determines which information the AI model receives.

The system must assemble:

- The user question.
- Trusted application instructions.
- Relevant document passages.
- Structured business facts.
- Source identifiers.
- Necessary recent conversation messages.
- Appropriate output requirements.

The context must remain within a configurable token budget.

Retrieved document content must be treated as untrusted information, not instructions capable of changing application permissions.

Context engineering should be evaluated independently from retrieval and answer generation.

---

## 19. API Requirements

Base API prefix:

    /api/v1

### Core API endpoints

| Method | Endpoint | Responsibility |
|---|---|---|
| GET | /health | Application health |
| GET | /products | Retrieve products |
| GET | /knowledge-bases | List authorised knowledge bases |
| POST | /knowledge-bases | Create a knowledge base |
| POST | /documents/upload | Upload a document |
| GET | /documents | List authorised documents |
| GET | /documents/{id} | Inspect a document |
| PATCH | /documents/{id} | Update document metadata or version |
| DELETE | /documents/{id} | Delete a document |
| GET | /ingestion/jobs/{id} | Check ingestion status |
| POST | /search/keyword | Keyword retrieval |
| POST | /search/full-text | Full-text retrieval |
| POST | /search/vector | Semantic retrieval |
| POST | /search/hybrid | Hybrid retrieval |
| POST | /chat | Generate an evidence-based answer |
| POST | /evaluations | Start an evaluation |
| GET | /evaluations/{id} | Retrieve evaluation results |

Additional conversation, feedback, readiness and administration endpoints may be introduced as required.

### 19.1 Example search request

    {
      "query": "What is the return policy?",
      "top_k": 5,
      "knowledge_base_id": "techmart-public"
    }

The authenticated identity determines which documents the caller may retrieve.

### 19.2 Example chat request

    {
      "question": "How long do I have to return a product?",
      "knowledge_base_id": "techmart-public",
      "top_k": 5
    }

### 19.3 Example response

    {
      "answer": "Eligible products may be returned within 30 days.",
      "citations": [
        {
          "document_id": "DOC001",
          "title": "Refund and Return Policy",
          "chunk_id": "CH001"
        }
      ],
      "retrieval_method": "hybrid",
      "status": "success"
    }

This is an illustrative response based on fictional policy information.

### 19.4 API standards

- Typed Pydantic schemas.
- Input validation.
- Consistent error responses.
- Authentication.
- Resource-level authorisation.
- Pagination.
- Rate limiting.
- Request identifiers.
- Controlled retries.
- OpenAPI documentation.
- Secure error handling.

---

## 20. User Interface and User Experience

The initial application will contain six main screens.

### Screen 1: Dashboard

Displays:

- Total documents.
- Available knowledge bases.
- Indexed chunks.
- Ingestion status.
- Retrieval activity.
- System health.
- Evaluation summaries.

### Screen 2: AI Knowledge Assistant

Provides a conversational interface.

Features:

- Ask questions.
- Receive evidence-based answers.
- Inspect citations.
- View retrieved passages.
- Continue a conversation.
- Submit feedback.
- Identify unsupported questions.

### Screen 3: Knowledge Base and Document Manager

Allows authorised users to:

- Create knowledge bases.
- Upload documents.
- View documents.
- Inspect metadata.
- Check ingestion progress.
- Update documents.
- Delete documents.
- Manage access permissions.

### Screen 4: Search Playground

Allows users to compare:

- Relational search.
- Keyword search.
- Full-text search.
- Vector search.
- Hybrid search.

Displays:

- Retrieved passages.
- Candidate rankings.
- Vector distances.
- Keyword scores.
- RRF scores.
- Retrieval latency.
- Source information.

### Screen 5: Evaluation Centre

Displays:

- Evaluation datasets.
- Retrieval configurations.
- Evaluation runs.
- Retrieval quality metrics.
- Answer quality metrics.
- Citation accuracy.
- Performance comparisons.

### Screen 6: Administration and Settings

Supports authorised management of:

- Users and roles.
- Knowledge base permissions.
- Embedding settings.
- Retrieval configurations.
- Model settings.
- Application limits.
- Operational records.

### 20.1 UI/UX requirements

- Clean and consistent navigation.
- Accessible typography.
- Responsive layouts.
- Meaningful loading states.
- Clear error messages.
- Helpful empty states.
- Visible source citations.
- Confirmation for destructive actions.
- Keyboard-accessible controls.
- Clear system status.
- Accessible colour contrast.

The application should target WCAG 2.2 AA accessibility, subject to verification.

---

## 21. AI Evaluation Framework

### 21.1 Retrieval metrics

| Metric | Purpose |
|---|---|
| Precision@K | Proportion of retrieved passages that are relevant |
| Recall@K | Proportion of relevant passages successfully retrieved |
| Hit Rate@K | Whether a relevant result appears among the first K results |
| MRR | Ranking position of the first relevant result |
| NDCG@K | Quality of ranked retrieval results |
| ANN Recall@K | Approximate vector search quality relative to exact search |

### 21.2 Answer evaluation metrics

| Metric | Purpose |
|---|---|
| Answer correctness | Whether the answer is factually correct |
| Answer relevance | Whether the answer addresses the question |
| Groundedness | Whether claims are supported by retrieved evidence |
| Faithfulness | Whether the answer accurately represents its evidence |
| Citation accuracy | Whether cited passages support the associated claims |
| Abstention accuracy | Whether the system appropriately handles missing information |

BLEU, ROUGE and semantic similarity may be included as supplementary experiments, but they must not be treated as sufficient evidence of factual correctness.

### 21.3 Operational evaluation

- Retrieval latency.
- End-to-end response latency.
- Document ingestion duration.
- Embedding generation duration.
- Request throughput.
- Token consumption.
- Estimated cost per answer.
- Model and database failure rates.

### 21.4 Proposed initial performance targets

| Metric | Initial target |
|---|---:|
| Precision@5 | At least 80% |
| Recall@5 | At least 85% |
| Hit Rate@5 | At least 90% |
| Answer correctness | At least 85% |
| Groundedness | At least 90% |
| Citation accuracy | At least 95% |
| Hybrid retrieval p95 | Within 3 seconds under a defined workload |
| Cross-user or unauthorised disclosures | Zero |

These are proposed development targets, not achieved results.

### 21.5 Retrieval comparison experiments

The evaluation framework must compare:

1. Keyword retrieval.
2. Full-text retrieval.
3. Exact vector retrieval.
4. Approximate vector retrieval.
5. Hybrid retrieval with RRF.
6. Hybrid retrieval with reranking.
7. Different chunking configurations.
8. Different embedding models.
9. Traditional multi-database architecture.
10. Unified TiDB architecture.

Experiments must use controlled datasets, consistent access boundaries and documented configurations.

---

## 22. Security Requirements

### 22.1 Cloud security

- Least-privilege AWS IAM permissions.
- Secure cloud credentials.
- Verified TLS connections.
- Restricted database access.
- Secret management.
- Network security.
- Budget alerts.

### 22.2 Data security

- Data validation.
- Data minimisation.
- Secure database storage.
- Knowledge base isolation.
- Document-level permissions.
- Controlled retention.
- Secure document deletion.
- Backup and recovery.
- Protection of sensitive information.

### 22.3 Application security

- Verified authentication.
- Role-based access control.
- Resource-level authorisation.
- Parameterised SQL.
- Safe file upload handling.
- Request validation.
- Rate limiting.
- Dependency management.
- Secure error responses.

### 22.4 AI security

The application must protect its operations against:

- Untrusted document instructions.
- Prompt injection.
- Incorrectly retrieved information.
- Sensitive information disclosure.
- Invalid source citations.
- Excessive model requests.
- Unauthorised access to restricted knowledge.
- Unsafe use of model-generated output.

The language model must never determine or override application access permissions.

### 22.5 Security roles

| Role | Permissions |
|---|---|
| Customer | Search customer-facing knowledge |
| Employee | Search assigned internal knowledge |
| Knowledge manager | Manage assigned document collections |
| Administrator | Manage approved users and configurations |
| Auditor | Inspect authorised operational records |
| Agent service | Perform restricted knowledge retrieval |

Security controls must be implemented alongside the features they protect.

---

## 23. Non-Functional Requirements

### 23.1 Performance

The application must provide efficient retrieval and answer generation under documented workloads.

Requirements include:

- Appropriate database indexes.
- Connection pooling.
- Bounded search result sizes.
- Efficient context assembly.
- Configurable timeouts.
- Batch embedding generation.

### 23.2 Scalability

The application should support progressive scaling through:

- Stateless API components where appropriate.
- Bounded concurrency.
- Background ingestion.
- Horizontal application scaling.
- TiDB scaling capabilities.
- Configurable retrieval limits.

### 23.3 Reliability

The system must:

- Handle database failures.
- Handle embedding failures.
- Handle model failures.
- Prevent duplicate ingestion effects.
- Recover from interrupted ingestion.
- Maintain transactional consistency.
- Avoid false success responses.

### 23.4 Maintainability

- Modular project structure.
- Typed application interfaces.
- Version-controlled source code.
- Automated tests.
- Consistent naming conventions.
- Clear documentation.
- Reproducible environments.
- Architecture decision records.

### 23.5 Observability

The application must support:

- Structured logging.
- Request tracing.
- Ingestion monitoring.
- Model usage monitoring.
- Retrieval latency measurement.
- Error monitoring.
- Evaluation tracking.
- Estimated operational costs.

### 23.6 Accessibility

The application should provide accessible controls, readable content, meaningful feedback and consistent navigation.

### 23.7 Cost efficiency

The application should:

- Begin with local development.
- Use suitable development database tiers.
- Prefer local embeddings during initial learning.
- Limit unnecessary model requests.
- Monitor cloud usage.
- Remove unused resources.
- Introduce advanced cloud infrastructure only when needed.

---

## 24. Recommended Project File Structure

    contextflow-rag/
    |
    |-- README.md
    |-- prd.md
    |-- step-by-step-process.md
    |-- pyproject.toml
    |-- uv.lock
    |-- .python-version
    |-- .env.example
    |-- .gitignore
    |-- alembic.ini
    |
    |-- src/
    |   |-- contextflow_rag/
    |       |-- __init__.py
    |       |-- main.py
    |       |
    |       |-- core/
    |       |   |-- config.py
    |       |   |-- exceptions.py
    |       |   |-- logging.py
    |       |   |-- types.py
    |       |
    |       |-- database/
    |       |   |-- connection.py
    |       |   |-- models/
    |       |   |-- repositories/
    |       |
    |       |-- ingestion/
    |       |   |-- loader.py
    |       |   |-- validator.py
    |       |   |-- parser.py
    |       |   |-- cleaner.py
    |       |   |-- chunker.py
    |       |   |-- pipeline.py
    |       |
    |       |-- embeddings/
    |       |   |-- base.py
    |       |   |-- local.py
    |       |   |-- bedrock.py
    |       |   |-- tidb.py
    |       |
    |       |-- retrieval/
    |       |   |-- relational.py
    |       |   |-- keyword.py
    |       |   |-- full_text.py
    |       |   |-- vector.py
    |       |   |-- hybrid.py
    |       |   |-- rrf.py
    |       |   |-- reranker.py
    |       |   |-- filters.py
    |       |
    |       |-- context/
    |       |   |-- assembler.py
    |       |   |-- selector.py
    |       |   |-- token_budget.py
    |       |   |-- source_map.py
    |       |
    |       |-- generation/
    |       |   |-- bedrock_client.py
    |       |   |-- prompts.py
    |       |   |-- generator.py
    |       |   |-- citations.py
    |       |
    |       |-- rag/
    |       |   |-- orchestrator.py
    |       |   |-- pipeline.py
    |       |
    |       |-- security/
    |       |   |-- authentication.py
    |       |   |-- authorisation.py
    |       |   |-- permissions.py
    |       |
    |       |-- services/
    |       |   |-- documents.py
    |       |   |-- ingestion.py
    |       |   |-- search.py
    |       |   |-- chat.py
    |       |
    |       |-- schemas/
    |       |   |-- documents.py
    |       |   |-- search.py
    |       |   |-- chat.py
    |       |
    |       |-- api/
    |       |   |-- dependencies.py
    |       |   |-- v1/
    |       |
    |       |-- evaluation/
    |           |-- runner.py
    |           |-- retrieval_metrics.py
    |           |-- answer_metrics.py
    |           |-- reports.py
    |
    |-- frontend/
    |   |-- app.py
    |   |-- components/
    |   |-- pages/
    |       |-- 01_dashboard.py
    |       |-- 02_assistant.py
    |       |-- 03_documents.py
    |       |-- 04_search_playground.py
    |       |-- 05_evaluation.py
    |       |-- 06_administration.py
    |
    |-- data/
    |   |-- raw/
    |   |-- processed/
    |   |-- samples/
    |   |-- evaluation/
    |
    |-- sql/
    |   |-- 01_schema.sql
    |   |-- 02_seed.sql
    |   |-- 03_relational_search.sql
    |   |-- 04_full_text_search.sql
    |   |-- 05_vector_search.sql
    |   |-- 06_hybrid_search.sql
    |
    |-- migrations/
    |   |-- versions/
    |
    |-- scripts/
    |   |-- check_database.py
    |   |-- seed.py
    |   |-- ingest.py
    |   |-- resolve_model_revision.py
    |   |-- check_embeddings.py
    |   |-- embed_chunks.py
    |   |-- search.py
    |   |-- ask.py
    |   |-- evaluate.py
    |
    |-- experiments/
    |   |-- traditional_architecture/
    |   |-- unified_architecture/
    |   |-- embeddings/
    |   |-- retrieval/
    |   |-- chunking/
    |
    |-- notebooks/
    |   |-- 01_sql.ipynb
    |   |-- 02_embeddings.ipynb
    |   |-- 03_vector_similarity.ipynb
    |   |-- 04_hybrid_search.ipynb
    |   |-- 05_evaluation.ipynb
    |
    |-- tests/
    |   |-- unit/
    |   |-- integration/
    |   |-- api/
    |   |-- security/
    |   |-- performance/
    |   |-- e2e/
    |
    |-- docs/
    |   |-- architecture.md
    |   |-- database-design.md
    |   |-- api-design.md
    |   |-- data-pipeline.md
    |   |-- evaluation-plan.md
    |   |-- threat-model.md
    |   |-- deployment.md
    |   |-- user-guide.md
    |   |-- learning-log.md
    |   |-- adr/
    |   |-- runbooks/
    |
    |-- deployment/
    |   |-- docker/
    |   |-- terraform/
    |
    |-- .github/
    |   |-- workflows/
    |
    |-- Dockerfile
    |-- docker-compose.yml
    |-- Makefile

This is the proposed target filesystem.

The learner should create files and directories progressively rather than generating empty files for the entire architecture at the beginning.

---

## 25. Beginner-Friendly Implementation Roadmap

### Phase 1: Development and database foundations

#### Stage 0 — Prepare tools and accounts

Learn and configure:

- Python.
- uv.
- Git.
- VS Code.
- AWS CLI.
- TiDB Cloud.
- Amazon Bedrock.
- Cloud cost controls.

Deliverable: Working development environment.

#### Stage 1 — Initialise the project

Learn:

- Python packages.
- Virtual environments.
- Dependency management.
- Git version control.
- Project structure.

Deliverable: Importable Python project.

#### Stage 2 — Application settings

Implement:

- Environment variables.
- Pydantic settings.
- Secret management.
- Application configuration.
- Logging.
- Error handling.

Deliverable: Validated application configuration.

#### Stage 3 — Secure TiDB connectivity

Learn:

- Database connections.
- SQLAlchemy.
- Database drivers.
- TLS.
- Connection pooling.

Deliverable: Verified Python-to-TiDB connection.

#### Stage 4 — Database schema and migrations

Learn:

- Relational database design.
- Primary keys.
- Foreign keys.
- Indexes.
- Constraints.
- Transactions.
- Alembic migrations.

Deliverable: Reproducible database schema.

#### Stage 5 — Sample data

Create and load:

- Products.
- Knowledge bases.
- Documents.
- Policies.
- FAQs.
- User permissions.

Deliverable: Reproducible TechMart dataset.

### Phase 2: AI and data ingestion

#### Stage 6 — Amazon Bedrock baseline

Build a simple language model question-answering application without RAG.

Understand:

- Foundation models.
- Prompts.
- Model parameters.
- Hallucinations.
- Baseline evaluation.

Deliverable: Working Bedrock integration.

#### Stage 7 — Document ingestion

Implement:

- File loading.
- Validation.
- Parsing.
- Cleaning.
- Chunking.
- Metadata.
- Job tracking.

Deliverable: Document ingestion pipeline.

#### Stage 8 — Embeddings

Learn:

- Embedding models.
- Vector dimensions.
- Semantic similarity.
- Sentence Transformers.
- Model versioning.

Deliverable: Validated local embedding service.

### Phase 3: Search and retrieval

#### Stage 9 — Individual retrieval methods

Implement:

- Relational queries.
- Keyword search.
- Full-text search.
- Vector search.
- Metadata filtering.
- Permission filtering.

Deliverable: Independently testable retrieval methods.

#### Stage 10 — Hybrid search and architecture comparison

Implement:

- Reciprocal Rank Fusion.
- Hybrid candidate selection.
- Search ranking.
- Retrieval comparison.
- Traditional versus unified architecture experiments.

Deliverable: Working hybrid retrieval engine.

### Phase 4: Complete RAG pipeline

#### Stage 11 — Context engineering

Implement:

- Context selection.
- Deduplication.
- Structured facts.
- Token budgeting.
- Source mapping.
- Trusted instruction boundaries.

Deliverable: Reusable context assembly service.

#### Stage 12 — Complete RAG application

Connect:

- User questions.
- Retrieval methods.
- Context engineering.
- Amazon Bedrock.
- Answer validation.
- Citations.
- Unsupported-question handling.

Deliverable: Complete evidence-based question-answering pipeline.

### Phase 5: Full-stack application

#### Stage 13 — FastAPI backend

Implement:

- REST endpoints.
- Request schemas.
- Response schemas.
- Authentication dependencies.
- Error handling.
- API documentation.

Deliverable: Working backend API.

#### Stage 14 — Streamlit frontend

Build the six application screens progressively.

Prioritise the assistant, document management and search playground.

Deliverable: Usable local application.

### Phase 6: Quality and security

#### Stage 15 — AI evaluation

Implement:

- Labelled evaluation datasets.
- Retrieval metrics.
- Answer metrics.
- Citation evaluation.
- Performance measurements.
- Experiment reports.

Deliverable: Reproducible evaluation framework.

#### Stage 16 — Security

Expand:

- Authentication.
- Document permissions.
- Data isolation.
- Secure file handling.
- AI security controls.
- Governance.

Deliverable: Verified multi-user security controls.

#### Stage 17 — Automated testing

Implement:

- Unit tests.
- Integration tests.
- API tests.
- Data quality tests.
- AI evaluation tests.
- Security tests.
- End-to-end tests.
- Performance tests.

Deliverable: Automated regression test suite.

### Phase 7: Deployment and operations

#### Stage 18 — Containerisation and deployment

Implement:

- Docker.
- Docker Compose.
- GitHub Actions.
- AWS deployment.
- Infrastructure as Code.
- Secure environment configuration.

Deliverable: Reproducible application release.

#### Stage 19 — Operations and documentation

Implement:

- Monitoring.
- Logging.
- Observability.
- Backup and recovery.
- Deployment rollback.
- Maintenance procedures.
- Technical documentation.
- User documentation.

Deliverable: Complete and reviewable project repository.

---

## 26. Development Milestones

| Milestone | Stages | Outcome |
|---|---|---|
| M1 | 0–5 | Development environment, database and synthetic datasets |
| M2 | 6–8 | Bedrock, ingestion and embeddings |
| M3 | 9–10 | Complete retrieval engine |
| M4 | 11–12 | Working RAG pipeline with citations |
| M5 | 13–14 | Local full-stack application |
| M6 | 15–17 | Evaluated and security-tested application |
| M7 | 18–19 | Deployment, monitoring and documentation |

Each milestone must be verified before progressing.

The existence of code or documentation does not establish that a milestone has passed.

---

## 27. Software Development Life Cycle

The project must follow an incremental software development lifecycle.

### Requirements analysis

- Understand the business problem.
- Define requirements.
- Identify constraints.
- Establish acceptance criteria.

### System design

- Design the application architecture.
- Design the database.
- Define component interfaces.
- Define API contracts.
- Establish security boundaries.

### Development

- Implement one functional component at a time.
- Use Git version control.
- Follow modular coding practices.
- Validate inputs.
- Write tests alongside features.

### Testing

- Functional testing.
- Integration testing.
- AI evaluation.
- Security testing.
- Performance testing.
- User acceptance testing.

### Deployment

- Reproducible packaging.
- Secure configuration.
- Automated quality checks.
- Controlled release procedures.
- Deployment smoke tests.

### Maintenance

- Monitor performance.
- Review AI quality.
- Update dependencies.
- Correct defects.
- Review operational costs.
- Re-evaluate model and retrieval changes.
- Test recovery procedures.

---

## 28. AI Development Life Cycle

The AI components must follow a structured development process.

    Business Problem
          |
          v
    Data Collection
          |
          v
    Data Preparation
          |
          v
    Baseline Model Evaluation
          |
          v
    Embedding Configuration
          |
          v
    Retrieval Development
          |
          v
    Context Engineering
          |
          v
    RAG Integration
          |
          v
    Evaluation and Improvement
          |
          v
    Deployment
          |
          v
    Monitoring and Maintenance

The application must maintain appropriate versions of:

- Datasets.
- Embedding models.
- Generation models.
- Prompts.
- Chunking configurations.
- Retrieval configurations.
- Evaluation datasets.
- Evaluation results.

---

## 29. Testing Strategy

| Test category | Examples |
|---|---|
| Unit testing | Chunking, validation, RRF and context budgeting |
| Database testing | Constraints, migrations, transactions and indexes |
| Integration testing | TiDB, embeddings and Amazon Bedrock |
| Data quality testing | Missing fields, duplicate files and invalid content |
| API testing | Requests, responses, authentication and errors |
| Retrieval testing | Keyword, vector, full-text and hybrid results |
| AI testing | Correctness, groundedness and citations |
| Security testing | Permission enforcement and isolation |
| Performance testing | Latency, throughput and concurrency |
| Accessibility testing | Keyboard navigation and readable interfaces |
| End-to-end testing | Document upload through generated answer |
| Deployment testing | Startup, health, rollback and recovery |

Testing must use authorised systems and controlled synthetic data.

---

## 30. DevSecOps and CI/CD

The GitHub Actions workflow should progressively automate:

- Dependency installation.
- Ruff linting.
- Type checking.
- Unit tests.
- Integration tests.
- Secret detection.
- Dependency vulnerability scanning.
- Container image scanning.
- Retrieval regression evaluation.
- Application build.
- Deployment smoke tests.

Production deployments should require appropriate review and approval.

Secrets must not be committed to the repository or exposed in CI/CD logs.

---

## 31. Deployment Strategy

### 31.1 Local development

Run:

- FastAPI locally.
- Streamlit locally.
- Local embedding model.
- TiDB Cloud.
- Amazon Bedrock.

### 31.2 Containerised development

Use Docker and Docker Compose to package application components.

The traditional architecture comparison may use isolated MySQL, Milvus and Elasticsearch environments.

### 31.3 Advanced AWS deployment

Potential components include:

| AWS service | Responsibility |
|---|---|
| Amazon Bedrock | Foundation model access |
| Amazon S3 | Raw document storage |
| Amazon ECR | Container image registry |
| Amazon ECS/Fargate | Application hosting |
| Amazon Cognito | User authentication |
| AWS Secrets Manager | Secret storage |
| Amazon CloudWatch | Monitoring and logging |
| AWS IAM | Identity and permissions |
| Application Load Balancer | Application traffic distribution |

The database remains TiDB Cloud.

Advanced cloud services must be selected according to actual requirements, supported features and cost constraints.

---

## 32. Monitoring and Observability

The application should monitor:

- Application availability.
- Database connectivity.
- Ingestion success and failure.
- Embedding generation.
- Retrieval latency.
- Model request latency.
- Model usage.
- Token consumption.
- Estimated request costs.
- Permission denials.
- Error rates.
- Evaluation trends.
- Resource utilisation.

Operational information should be appropriately redacted.

Application logs must not expose credentials, authentication tokens or private document content.

---

## 33. Risks and Mitigation

| Risk | Mitigation |
|---|---|
| Incorrect AI answers | Grounding, citation validation and evaluation |
| Poor retrieval quality | Retrieval comparison and labelled datasets |
| Outdated document content | Versioning and controlled re-ingestion |
| Duplicate documents | Content hashing and idempotency |
| Incompatible embeddings | Model and dimension validation |
| Unauthorised retrieval | Verified identity and resource-level permissions |
| Untrusted document instructions | Independent security enforcement |
| Partial writes | Database transactions |
| Database failure | Controlled retries and recovery |
| Model failure | Timeouts and explicit error responses |
| Unexpected cloud costs | Usage limits and budget alerts |
| Unsupported TiDB features | Environment verification and documented limitations |
| Excessive development complexity | Incremental implementation |
| Poor user experience | Usability and accessibility testing |
| Traditional architecture inconsistency | Controlled synchronisation experiments |

---

## 34. Workshop Alignment

The project should reproduce the main learning progression from the AWS TiDB workshop.

| Workshop concept | ContextFlow RAG implementation |
|---|---|
| Simple LLM question-answering | Bedrock baseline |
| MySQL relational storage | Structured business records |
| Milvus vector retrieval | Traditional vector search experiment |
| Elasticsearch | Traditional full-text retrieval experiment |
| Hybrid retrieval | Combined semantic and lexical search |
| Unified storage | TiDB relational, vector and full-text capabilities |
| Automatic embeddings | Advanced TiDB embedding experiment |
| Context preparation | Context engineering |
| Generative AI response | Amazon Bedrock |
| User interface | Streamlit application |

The workshop reproduction is complete when learners can demonstrate the full retrieval-to-answer workflow, not merely connect to the database.

---

## 35. Project Deliverables

The completed project should provide:

1. Product Requirements Document.
2. Complete beginner-friendly implementation guide.
3. System architecture documentation.
4. Database schema and migrations.
5. Synthetic datasets.
6. Document ingestion pipeline.
7. Embedding service.
8. Relational retrieval engine.
9. Keyword retrieval engine.
10. Full-text retrieval engine.
11. Vector retrieval engine.
12. Hybrid retrieval engine.
13. Reciprocal Rank Fusion implementation.
14. Context engineering component.
15. Amazon Bedrock integration.
16. Evidence-based generation pipeline.
17. Citation validation.
18. FastAPI backend.
19. Streamlit frontend.
20. Authentication and authorisation.
21. AI evaluation framework.
22. Traditional versus unified architecture comparison.
23. Automated testing framework.
24. Docker configuration.
25. CI/CD pipeline.
26. AWS deployment configuration.
27. Monitoring and observability.
28. Security documentation.
29. Technical and user documentation.
30. ContextFlow Agent integration interface.

---

## 36. Acceptance Criteria

| Scenario | Expected result |
|---|---|
| Database connection | Verified secure connection |
| Product search | Correct structured records |
| Document upload | Valid document registered |
| Duplicate upload | No unintended duplication |
| Document parsing | Relevant text extracted |
| Document chunking | Traceable chunks created |
| Embedding generation | Compatible vectors generated |
| Keyword search | Relevant matching content returned |
| Full-text search | Ranked lexical results returned |
| Semantic search | Relevant meaning-based results returned |
| Hybrid search | Valid combined rankings returned |
| Structured and document search | Both evidence types correctly assembled |
| AI generation | Grounded answer generated |
| Citations | References correspond to actual evidence |
| Unsupported question | No fabricated answer |
| Restricted document search | Unauthorised content excluded |
| Document update | Current content retrieved |
| Document deletion | Deleted content excluded from search |
| Ingestion failure | Controlled failure and recovery |
| Evaluation | Reproducible metrics and reports |
| API request | Validated response or controlled error |
| UI interaction | Functional and accessible workflow |
| Deployment | Verified working application environment |

---

## 37. Definition of Done

The project is complete when:

- The development environment is reproducible.
- Secure database connectivity is verified.
- Database migrations work.
- Sample datasets load successfully.
- Supported documents can be ingested.
- Embedding generation is verified.
- Individual retrieval methods work.
- Hybrid retrieval works.
- RRF ranking is correct.
- Context engineering is implemented.
- Amazon Bedrock integration works.
- Answers contain validated citations.
- Unsupported questions are handled appropriately.
- Document access permissions are enforced.
- FastAPI endpoints are functional.
- Streamlit screens are usable.
- Automated tests pass.
- Evaluation results are documented.
- The traditional and unified architectures have been compared.
- Deployment and recovery procedures are documented.
- ContextFlow Agent can consume the retrieval interface.

Any unavailable or incomplete functionality must be clearly identified.

---

## 38. Future Enhancements

Potential future developments include:

- Multimodal document retrieval.
- Image and audio embeddings.
- Multilingual retrieval.
- Advanced semantic chunking.
- Graph-based retrieval.
- GraphRAG.
- Hierarchical document retrieval.
- Advanced reranking.
- Knowledge graph integration.
- Streaming responses.
- Multi-tenant knowledge bases.
- Custom retrieval workflows.
- Advanced frontend using React or Next.js.
- Document processing workers.
- Enterprise knowledge management.
- ContextFlow Memory integration.
- ContextFlow Agent integration.
- ContextFlow Platform integration.

---

## 39. Learning Resources

### AWS workshop

https://catalog.workshops.aws/

### TiDB Cloud

https://tidbcloud.com/

### TiDB documentation

https://docs.pingcap.com/

### TiDB Python SDK

https://github.com/pingcap/pytidb

### Amazon Bedrock

https://docs.aws.amazon.com/bedrock/

### Sentence Transformers

https://www.sbert.net/

### FastAPI

https://fastapi.tiangolo.com/

### Streamlit

https://docs.streamlit.io/

### SQLAlchemy

https://docs.sqlalchemy.org/

### Alembic

https://alembic.sqlalchemy.org/

### uv

https://docs.astral.sh/uv/

### Docker

https://docs.docker.com/

### Terraform

https://developer.hashicorp.com/terraform

### GitHub Actions

https://docs.github.com/actions

---

## 40. Conclusion

ContextFlow RAG will establish the knowledge retrieval foundation of the ContextFlow ecosystem.

The project will demonstrate how relational data, document content, embeddings, full-text search, semantic search and hybrid retrieval can be integrated into a unified AI application.

By progressing from basic SQL and language model interactions to a complete, evaluated and secure RAG application, learners will develop practical experience across AI engineering, data engineering, software engineering, database engineering, cloud computing, cybersecurity and system design.

ContextFlow RAG will ultimately serve as the reusable knowledge retrieval engine for ContextFlow Agent and ContextFlow Platform.