#!/usr/bin/env python3
"""
Ingest career data into Chroma vector database
Loads O*NET and ESCO sample data and creates embeddings
"""

import os
import sys
import pandas as pd
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import logging
from tqdm import tqdm
import json
from dotenv import load_dotenv

# Add backend to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_sample_data():
    """Load sample career data from CSV files"""
    data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
    
    # Load O*NET sample data
    onet_path = os.path.join(data_dir, 'sample_onet.csv')
    esco_path = os.path.join(data_dir, 'sample_esco.csv')
    
    documents = []
    
    # O*NET data
    if os.path.exists(onet_path):
        df_onet = pd.read_csv(onet_path)
        for _, row in df_onet.iterrows():
            documents.append({
                "title": row['title'],
                "content": f"{row['title']}: {row['description']}. Required skills: {row['skills']}. {row.get('additional_info', '')}",
                "source": "O*NET",
                "category": row.get('category', 'General'),
                "experience_level": row.get('experience_level', 'entry_to_senior'),
                "skills_required": row['skills'],
                "salary_range": row.get('salary_range', 'Varies')
            })
    
    # ESCO data
    if os.path.exists(esco_path):
        df_esco = pd.read_csv(esco_path)
        for _, row in df_esco.iterrows():
            documents.append({
                "title": row['title'],
                "content": f"{row['title']}: {row['description']}. Key competencies: {row['competencies']}. {row.get('additional_info', '')}",
                "source": "ESCO",
                "category": row.get('category', 'General'),
                "experience_level": row.get('experience_level', 'entry_to_senior'),
                "skills_required": row['competencies'],
                "location": row.get('location', 'Global')
            })
    
    # Add synthetic career data if no CSV files
    if not documents:
        logger.warning("No CSV files found, using built-in sample data")
        documents = get_builtin_sample_data()
    
    logger.info(f"Loaded {len(documents)} career documents")
    return documents

def get_builtin_sample_data():
    """Fallback sample data if CSV files are missing"""
    return [
        {
            "title": "Data Scientist",
            "content": "Data Scientists analyze complex datasets to extract insights and build predictive models. They use statistical analysis, machine learning, and programming to solve business problems. Key responsibilities include data collection, cleaning, analysis, model development, and communicating findings to stakeholders.",
            "source": "O*NET",
            "category": "Technology",
            "experience_level": "entry_to_senior",
            "skills_required": "Python, R, SQL, Statistics, Machine Learning, Data Visualization",
            "salary_range": "$70k-$150k"
        },
        {
            "title": "Software Engineer",
            "content": "Software Engineers design, develop, test, and maintain software applications. They work with programming languages, frameworks, and development tools to create reliable software solutions. Responsibilities include writing code, debugging, code review, system architecture, and collaborating with product teams.",
            "source": "ESCO",
            "category": "Technology", 
            "experience_level": "entry_to_senior",
            "skills_required": "Programming Languages, Software Architecture, Testing, Git, Problem Solving",
            "salary_range": "$65k-$140k"
        },
        {
            "title": "Product Manager",
            "content": "Product Managers guide product development strategy and execution. They work with engineering, design, and business teams to define product requirements and roadmaps. Key skills include market research, user experience, project management, data analysis, and stakeholder communication.",
            "source": "O*NET",
            "category": "Business",
            "experience_level": "mid_to_senior",
            "skills_required": "Product Strategy, Market Research, Analytics, Communication, Project Management",
            "salary_range": "$80k-$160k"
        },
        {
            "title": "UX Designer",
            "content": "UX Designers research user needs and create intuitive interfaces for digital products. They conduct user research, create wireframes and prototypes, and test designs for usability. Essential skills include design thinking, user research, prototyping tools, and visual design principles.",
            "source": "ESCO",
            "category": "Design",
            "experience_level": "entry_to_senior", 
            "skills_required": "User Research, Wireframing, Prototyping, Figma/Sketch, Usability Testing",
            "salary_range": "$60k-$120k"
        },
        {
            "title": "Digital Marketing Manager",
            "content": "Digital Marketing Managers develop and execute online marketing campaigns across multiple channels. They analyze performance metrics, manage social media presence, and optimize conversion rates. Key skills include SEO/SEM, content marketing, analytics, social media management, and campaign optimization.",
            "source": "O*NET",
            "category": "Marketing",
            "experience_level": "mid_to_senior",
            "skills_required": "SEO/SEM, Google Analytics, Content Marketing, Social Media, Email Marketing",
            "salary_range": "$55k-$110k"
        },
        {
            "title": "Business Analyst",
            "content": "Business Analysts identify business needs and develop solutions to improve processes and systems. They gather requirements, analyze workflows, and recommend improvements. Essential skills include process analysis, requirements gathering, documentation, stakeholder management, and basic technical knowledge.",
            "source": "ESCO",
            "category": "Business",
            "experience_level": "entry_to_mid",
            "skills_required": "Process Analysis, Requirements Gathering, Documentation, Excel, SQL",
            "salary_range": "$50k-$95k"
        },
        {
            "title": "Cybersecurity Analyst",
            "content": "Cybersecurity Analysts protect organizational systems and data from security threats. They monitor networks, investigate incidents, and implement security measures. Key skills include network security, incident response, risk assessment, security tools, and compliance frameworks.",
            "source": "O*NET",
            "category": "Technology",
            "experience_level": "entry_to_senior",
            "skills_required": "Network Security, Incident Response, Risk Assessment, SIEM Tools, Compliance",
            "salary_range": "$60k-$130k"
        },
        {
            "title": "Project Manager",
            "content": "Project Managers plan, execute, and close projects while managing resources, timelines, and stakeholder expectations. They coordinate team activities, track progress, and ensure deliverables meet requirements. Essential skills include project planning, risk management, communication, and leadership.",
            "source": "ESCO",
            "category": "Business",
            "experience_level": "mid_to_senior",
            "skills_required": "Project Planning, Risk Management, Leadership, Communication, Agile/Scrum",
            "salary_range": "$65k-$125k"
        }
    ]

def ingest_data():
    """Main data ingestion function"""
    
    # Configuration
    persist_dir = os.getenv('CHROMA_PERSIST_DIR', './chroma_db')
    embedding_model_name = os.getenv('EMBEDDING_MODEL', 'sentence-transformers/all-MiniLM-L6-v2')
    collection_name = "career_roles"
    
    # Check if database exists
    if not os.path.exists(persist_dir):
        logger.error(f"Database directory not found: {persist_dir}")
        logger.error("Please run 'python scripts/setup_db.py' first")
        return False
    
    # Initialize Chroma client
    client = chromadb.PersistentClient(
        path=persist_dir,
        settings=Settings(anonymized_telemetry=False)
    )
    
    # Load embedding model
    logger.info(f"Loading embedding model: {embedding_model_name}")
    embedding_model = SentenceTransformer(embedding_model_name)
    
    # Get collection
    try:
        collection = client.get_collection(name=collection_name)
    except ValueError:
        logger.error(f"Collection '{collection_name}' not found. Run setup_db.py first.")
        return False
    
    # Load data
    documents = load_sample_data()
    
    # Check if data already exists
    current_count = collection.count()
    if current_count > 0:
        logger.info(f"Collection already contains {current_count} documents")
        user_input = input("Do you want to clear and re-ingest? (y/N): ")
        if user_input.lower() != 'y':
            logger.info("Skipping ingestion")
            return True
        
        # Clear collection
        collection.delete()
        logger.info("Cleared existing data")
    
    # Generate embeddings with progress bar
    logger.info("Generating embeddings...")
    contents = [doc["content"] for doc in documents]
    embeddings = []
    
    batch_size = 32
    for i in tqdm(range(0, len(contents), batch_size), desc="Creating embeddings"):
        batch = contents[i:i+batch_size]
        batch_embeddings = embedding_model.encode(batch).tolist()
        embeddings.extend(batch_embeddings)
    
    # Prepare metadata (exclude content from metadata)
    metadatas = []
    for doc in documents:
        metadata = {k: v for k, v in doc.items() if k != "content"}
        metadatas.append(metadata)
    
    # Generate IDs
    ids = [f"career_{i}_{hash(doc['title']) % 10000}" for i, doc in enumerate(documents)]
    
    # Upsert to collection
    logger.info("Upserting documents to collection...")
    collection.upsert(
        documents=contents,
        embeddings=embeddings,
        metadatas=metadatas,
        ids=ids
    )
    
    final_count = collection.count()
    logger.info(f"Successfully ingested {final_count} career documents")
    
    # Test retrieval
    logger.info("Testing retrieval...")
    test_query = "data science machine learning"
    test_embedding = embedding_model.encode([test_query]).tolist()[0]
    results = collection.query(
        query_embeddings=[test_embedding],
        n_results=3,
        include=['documents', 'metadatas']
    )
    
    logger.info("Top 3 results for 'data science machine learning':")
    for i, (doc, meta) in enumerate(zip(results['documents'][0], results['metadatas'][0])):
        logger.info(f"  {i+1}. {meta['title']}")
    
    return True

if __name__ == "__main__":
    success = ingest_data()
    if success:
        logger.info("\n✅ Data ingestion completed successfully!")
        logger.info("You can now start the FastAPI server with: uvicorn backend.main:app --reload")
    else:
        logger.error("\n❌ Data ingestion failed")
        sys.exit(1)