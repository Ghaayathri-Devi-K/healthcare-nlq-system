# healthcare-nlq-system

<!-- TITLE & HEADER -->
<h1 align="center">🏥 Natural Language Query-Based Healthcare Information Retrieval System</h1>
<h3 align="center">Empowering Clinicians to Query Patient Data Using Plain English — No SQL Required</h3>

<!-- TECH / APPLICATION LOGO BELT -->
<p align="center">
  <!-- Backend & APIs -->
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/python/python-original.svg" width="60" title="Python" />
  &nbsp;&nbsp;
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/fastapi/fastapi-original.svg" width="60" title="FastAPI" />
  &nbsp;&nbsp;
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/docker/docker-original.svg" width="70" title="Docker" />
  &nbsp;&nbsp;
  
  <!-- Database -->
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/postgresql/postgresql-original.svg" width="60" title="PostgreSQL" />
  &nbsp;&nbsp;
  
  <!-- Frontend -->
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/react/react-original.svg" width="60" title="React" />
  &nbsp;&nbsp;
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/javascript/javascript-original.svg" width="55" title="JavaScript" />
  &nbsp;&nbsp;
  
  <!-- Cloud & Deployment -->
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/amazonwebservices/amazonwebservices-original-wordmark.svg" width="70" title="AWS" />
  &nbsp;&nbsp;
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Framework-FastAPI-009688?style=for-the-badge&logo=fastapi" />
  <img src="https://img.shields.io/badge/LLM-Groq-FF6F00?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Database-PostgreSQL-336791?style=for-the-badge&logo=postgresql" />
  <img src="https://img.shields.io/badge/Frontend-React-61DAFB?style=for-the-badge&logo=react" />
  <img src="https://img.shields.io/badge/Cloud-AWS-FF9900?style=for-the-badge&logo=amazonaws" />
  <img src="https://img.shields.io/badge/Data-Synthea-4CAF50?style=for-the-badge" />
</p>

---

> 💭 *"Healthcare data holds the answers — but only if you can ask the right questions."*  
> This system bridges the gap between clinical expertise and database complexity, making healthcare analytics accessible to everyone.

---

## 🧩 Overview

The **Natural Language Query-Based Healthcare Information Retrieval System** transforms how clinicians, analysts, and researchers interact with electronic health records (EHR). By converting plain English questions into validated SQL queries, it eliminates the technical barrier that prevents healthcare professionals from directly accessing critical patient insights.

Built on a **hybrid NLQ-to-SQL engine** combining **template matching** and **LLM-assisted generation**, the system provides **real-time analytics**, **interactive visualizations**, and **full query auditability** — all while maintaining the security and explainability required in healthcare environments.

---

## ⚙️ Architecture

<table>
<tr>
<td align="center">
  <img src="https://img.shields.io/badge/Client-Layer-blue?style=flat-square" /><br/>
  <b>React Dashboard</b><br/>
  Hosted on AWS S3<br/>
  <i>Natural language input + visualization</i>
</td>
<td align="center">
  <img src="https://img.shields.io/badge/Application-Layer-green?style=flat-square" /><br/>
  <b>FastAPI + Docker</b><br/>
  Running on AWS EC2<br/>
  <i>NLQ Engine + SQL Validation</i>
</td>
<td align="center">
  <img src="https://img.shields.io/badge/Data-Layer-yellow?style=flat-square" /><br/>
  <b>Neon PostgreSQL</b><br/>
  Serverless Cloud Database<br/>
  <i>Synthea healthcare dataset</i>
</td>
<td align="center">
  <img src="https://img.shields.io/badge/LLM%20Reasoning-Layer-red?style=flat-square" /><br/>
  <b>Groq Engine</b><br/>
  Fast LLM Inference<br/>
  <i>SQL generation from natural language</i>
</td>
</tr>
</table>

---

## 💡 Key Features

| Feature | Description |
|----------|-------------|
| 🗣️ **Natural Language Interface** | Ask questions in plain English — no SQL knowledge required |
| 🧠 **Hybrid NLQ Engine** | Template matching for common queries + LLM for complex analytics |
| 🔒 **SQL Validation & Security** | Blocks unsafe operations (DROP, DELETE, UPDATE) with whitelist-based filtering |
| 📊 **Real-Time Visualization** | Interactive charts and tables for immediate insights |
| 📝 **Query Auditability** | Complete logging of user inputs, generated SQL, and execution metrics |
| ☁️ **Cloud-Native Architecture** | Deployed on AWS (EC2, S3) with serverless PostgreSQL (Neon) |
| 🐳 **Containerized Deployment** | Dockerized backend for portability and reproducibility |
| 🏥 **Healthcare-Grade Data** | Built on Synthea synthetic patient records (FHIR-compliant) |
| ⚡ **Sub-Second Response** | Template queries execute in <500ms |
| 🔍 **Explainable AI** | Every SQL query is visible and auditable |

---

## 🏗️ System Flow

<img width="1387" height="858" alt="healthcare-nlq-system-architecture-diagram drawio (2)" src="https://github.com/user-attachments/assets/69aa40fb-08a7-42b4-9f4a-24ddb6b3d0eb" />


---

## 💬 Example Queries

<details>
<summary>📊 <b>Sample Natural Language Queries</b></summary>
<p>

| User Query | Generated SQL | Response Time |
|------------|---------------|---------------|
| "Show all patients" | `SELECT * FROM patients;` | <500ms |
| "List patients with diabetes" | `SELECT * FROM patients p JOIN conditions c ON p.patient_id = c.patient_id WHERE c.condition_description ILIKE '%diabetes%';` | <500ms |
| "Count medications by type" | `SELECT medication_code, COUNT(*) FROM medications GROUP BY medication_code;` | ~1s |
| "Show encounters in 2020" | `SELECT * FROM encounters WHERE EXTRACT(YEAR FROM encounter_date) = 2020;` | ~1s |
| "Average observation value per patient" | `SELECT patient_id, AVG(value) FROM observations GROUP BY patient_id;` | ~2s |

</p>
</details>

---

## 🧮 Data Pipeline Components

| Component | Technology | Description |
|------------|-------------|-------------|
| **Data Source** | Synthea | Synthetic patient generator with 100,000+ records |
| **ETL Pipeline** | Python, Pandas | Extract, Transform, Load synthetic healthcare data |
| **Storage** | Neon PostgreSQL | Serverless cloud database with SSL encryption |
| **Backend** | FastAPI | RESTful microservices for query processing |
| **NLQ Engine** | Template Matching + Groq LLM | Hybrid natural language to SQL conversion |
| **Frontend** | React + Vite | Interactive analytics dashboard |
| **Deployment** | Docker, AWS EC2, S3 | Containerized, scalable cloud architecture |
| **Security** | SQL Validator, CORS, SSL/TLS | Multi-layer security controls |

---

## 🖥️ Dashboard Preview

> 📊 **The React dashboard provides:**
> - Natural language query input field  
> - Real-time SQL generation display  
> - Tabular results with pagination  
> - Auto-generated charts (bar, line, pie) based on query patterns  
> - Query history sidebar for quick access to previous searches  
>  
> 💡 Designed for clinicians, medical students, and healthcare analysts who need fast, reliable access to patient data.

---

## 🧠 Applications

<details>
<summary>🏥 <b>Healthcare Institutions</b></summary>
<p>

* Unified query interface for clinicians and analysts  
* Real-time patient data exploration without IT dependency  
* Accelerated clinical research with LLM-based analytics  
* HIPAA-ready architecture (with proper data de-identification)  

</p>
</details>

<details>
<summary>📚 <b>Medical Education & Research</b></summary>
<p>

* Teaching tool for database systems and health informatics  
* Research platform for EHR analytics studies  
* Synthetic data playground for students and trainees  
* Foundation for advanced AI-healthcare projects  

</p>
</details>

<details>
<summary>🏢 <b>Healthcare Analytics Teams</b></summary>
<p>

* Self-service analytics for non-technical staff  
* Rapid prototyping of clinical reports  
* Population health monitoring and trend analysis  
* Integration-ready for existing EHR systems  

</p>
</details>

---

## 🛠️ Installation & Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/healthcare-nlq-system.git
cd healthcare-nlq-system

# Backend Setup
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your credentials:
# - DATABASE_URL (Neon PostgreSQL)
# - GROQ_API_KEY
# - AWS credentials (for deployment)

# Load synthetic data
python etl/load_synthea_data.py

# Run FastAPI backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Frontend Setup (in new terminal)
cd ../frontend
npm install
npm run dev

# Build for production
npm run build

# Deploy to AWS S3
aws s3 sync dist/ s3://your-bucket-name --acl public-read
```

---

## 🐳 Docker Deployment

```bash
# Build Docker image
docker build -t healthcare-nlq-backend .

# Run container
docker run -d -p 8000:8000 \
  -e DATABASE_URL="your_neon_connection_string" \
  -e GROQ_API_KEY="your_groq_api_key" \
  healthcare-nlq-backend

# Or use Docker Compose
docker-compose up -d
```

---

## 🧩 Tech Stack

| Category | Technologies |
|-----------|---------------|
| **Frameworks** | FastAPI, React, Vite |
| **LLM** | Groq (Llama-based inference) |
| **Database** | PostgreSQL 16 (Neon Serverless) |
| **ORM** | SQLAlchemy + psycopg2 |
| **Containerization** | Docker |
| **Cloud** | AWS EC2, AWS S3, Elastic IP |
| **Data Source** | Synthea Synthetic Patient Generator |
| **Visualization** | Chart.js, React Table |
| **Security** | CORS, SSL/TLS, AWS Security Groups |

---

## 🔒 Security & Compliance

> **Built-in Security Layers:**  
>  
> 🛡️ **SQL Validator** - Blocks DROP, DELETE, UPDATE, ALTER operations  
> 📋 **Whitelist-based** - Only authorized tables and fields accessible  
> 🔐 **SSL/TLS Encryption** - Secure database connections  
> 📝 **Audit Logging** - Complete query history with timestamps  
> 🔑 **CORS Protection** - Restricted frontend-backend communication  
>  
> 🏥 **Future HIPAA Compliance:**  
> - Role-based access control (RBAC)  
> - PHI de-identification pipeline  
> - Enhanced audit trails with user tracking

---

## 📊 Performance Metrics

### Query Execution Times

| Query Type | Avg Response Time | Accuracy |
|------------|-------------------|----------|
| Template-matched (simple) | <500ms | ~100% |
| Template-matched (filtered) | <500ms | ~100% |
| LLM-generated (aggregation) | 1-2s | ~95% |
| LLM-generated (multi-table JOIN) | 2-3s | ~85% |

### Test Environment
- **Instance:** AWS EC2 t2.micro (1 vCPU, 1 GB RAM)
- **Database:** Neon PostgreSQL (serverless)
- **Dataset Size:** 100,000+ records across 6 tables

---

## 🔮 Future Enhancements

**Security & Compliance:**
- ✅ Role-Based Access Control (RBAC)
- ✅ PHI Anonymization for HIPAA compliance
- ✅ Enhanced audit logging with user tracking

**Performance & Scalability:**
- ✅ SQL optimization engine with query planning
- ✅ Kubernetes deployment for auto-scaling
- ✅ Redis caching layer for frequent queries
- ✅ Advanced multi-table JOIN support

**Intelligence:**
- ✅ Domain-specific LLM fine-tuning on medical terminology
- ✅ Conversational query refinement (follow-up questions)
- ✅ Predictive analytics and trend detection

**Integration:**
- ✅ FHIR-compliant data ingestion
- ✅ EHR system connectors (EPIC, Cerner)
- ✅ Multi-institution data federation

---

## 📚 Research & Documentation

This project was developed as part of **CS 51550 - Database Systems** at Purdue University Northwest under the guidance of **Dr. Shafkat Islam**.

### Key References
- [Synthea: Synthetic Patient Generator](https://academic.oup.com/jamia) (J. Am. Med. Inform. Assoc., 2018)
- [FastAPI Framework Documentation](https://fastapi.tiangolo.com/)
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/)
- [AWS Architecture Best Practices](https://aws.amazon.com/architecture/)
- [FHIR Healthcare Data Standards](https://www.hl7.org/fhir/)

---

## 👥 Authors & Credits

| Name | Role | LinkedIn | Email |Portfolio|
|------|------|-----------|-------|-------|
| **Ghaayathri Devi Kannan** | Project Engineer | [LinkedIn](https://www.linkedin.com/in/ghaayathri-devi-k-21089b231/) | kgd.careers@gmail.com | [Portfolio](https://portfolio-9a63a.web.app/)

---

## 🏆 Acknowledgments

- **Dr. Shafkat Islam** — Course Instructor, Purdue University, Hammond, IN, USA
- **Synthea Team** — Open-source synthetic healthcare data generator
- **Groq** — Fast LLM inference API for natural language processing
- **Neon** — Serverless PostgreSQL infrastructure
- **AWS** — Cloud deployment and hosting services
- **FastAPI & React Communities** — Excellent frameworks and documentation

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🌍 Vision

> *"The future of healthcare analytics isn't just about data — it's about accessibility and empowerment."*  
>  
> Our system democratizes access to clinical insights, enabling healthcare professionals to focus on what they do best: **caring for patients** — while letting AI handle the technical complexity of data retrieval.

By removing the SQL barrier, we accelerate **data-driven decision-making** in healthcare, making critical insights accessible to clinicians, researchers, and analysts at the moment they need them most.

---

## 📞 Contact & Support

For questions, feedback, or collaboration opportunities:

- 📧 Email: kgd.careers@gmail.com
- 💼 LinkedIn: [Ghaayathri Devi K](https://www.linkedin.com/in/ghaayathri-devi-k-21089b231/)

---

<h3 align="center">💊 Healthcare Intelligence. Simplified.</h3>

<p align="center">
  <img src="https://img.shields.io/badge/Version-1.0.0-lightgrey?style=flat-square" />
  <img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square" />
  <img src="https://img.shields.io/badge/Status-Active-success?style=flat-square" />
  <img src="https://img.shields.io/badge/PRs-Welcome-brightgreen?style=flat-square" />
</p>

<p align="center">
  <sub>Built with ❤️ for the healthcare community</sub>
</p>
