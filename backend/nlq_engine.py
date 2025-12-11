# import re
# import os
# from typing import Dict, List, Any, Optional
# from groq import Groq

# class NLQEngine:
#     """Hybrid Natural Language Query Engine - Templates + LLM"""
    
#     def __init__(self, use_llm: bool = True):
#         self.patterns = self._init_patterns()
#         self.use_llm = use_llm
        
#         # Initialize Groq client if LLM is enabled
#         if self.use_llm:
#             api_key = os.getenv('GROQ_API_KEY')
#             if not api_key:
#                 print("⚠️  WARNING: GROQ_API_KEY not found. LLM disabled.")
#                 self.use_llm = False
#             else:
#                 self.client = Groq(api_key=api_key)
#                 self.model = "llama-3.3-70b-versatile"  # Best Groq model
#                 print("✅ Groq LLM initialized successfully")
    
#     def _get_schema_context(self) -> str:
#         """Database schema for LLM context with query type detection"""
#         return """
# You are a PostgreSQL expert. Generate ONLY valid SQL queries based on the user's natural language question.

# DATABASE SCHEMA:

# 1. patients table:
#    - patient_id (VARCHAR, PRIMARY KEY)
#    - first_name, last_name (VARCHAR)
#    - gender (VARCHAR: 'M' or 'F')
#    - birth_date (DATE)
#    - city, state (VARCHAR)
#    - healthcare_expenses, healthcare_coverage (DECIMAL)

# 2. encounters table:
#    - encounter_id (VARCHAR, PRIMARY KEY)
#    - patient_id (VARCHAR, FOREIGN KEY → patients)
#    - encounter_date (TIMESTAMP)
#    - encounter_class (VARCHAR: 'ambulatory', 'emergency', 'inpatient', 'wellness')
#    - encounter_type (VARCHAR)
#    - encounter_cost, payer_coverage (DECIMAL)

# 3. conditions table:
#    - condition_id (SERIAL, PRIMARY KEY)
#    - patient_id (VARCHAR, FOREIGN KEY → patients)
#    - encounter_id (VARCHAR, FOREIGN KEY → encounters)
#    - condition_description (TEXT)
#    - onset_date (DATE)
#    - resolved_date (DATE, NULL = still active)

# 4. medications table:
#    - medication_id (SERIAL, PRIMARY KEY)
#    - patient_id (VARCHAR, FOREIGN KEY → patients)
#    - encounter_id (VARCHAR, FOREIGN KEY → encounters)
#    - medication_description (TEXT)
#    - start_date, stop_date (DATE, NULL = still taking)
#    - base_cost, payer_coverage, total_cost (DECIMAL)

# 5. observations table:
#    - observation_id (SERIAL, PRIMARY KEY)
#    - patient_id (VARCHAR, FOREIGN KEY → patients)
#    - encounter_id (VARCHAR, FOREIGN KEY → encounters)
#    - observation_date (TIMESTAMP)
#    - observation_description (TEXT)
#    - value (DECIMAL)
#    - units (VARCHAR)
#    - observation_type (VARCHAR)

# CRITICAL RULES:
# 1. Use SELECT queries ONLY (no INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE)
# 2. For active conditions: WHERE resolved_date IS NULL
# 3. For active medications: WHERE stop_date IS NULL
# 4. Use ILIKE for case-insensitive text search (e.g., ILIKE '%diabetes%')
# 5. Always add LIMIT 100 to prevent huge result sets
# 6. Use proper table aliases (p for patients, c for conditions, m for medications, e for encounters)

# QUERY TYPE DETECTION - VERY IMPORTANT:

# **AGGREGATION QUERIES** (return summary/counts, NOT patient details):
# - Keywords: "which", "what", "top", "most", "count", "how many", "average", "total"
# - Examples:
#   * "Which city has the most diabetic patients" → GROUP BY city, return city + count
#   * "What is the most common condition" → GROUP BY condition, return condition + count
#   * "Top 5 medications" → GROUP BY medication, return medication + count
#   * "How many patients have diabetes" → Return single count
#   * "Which city has most patients" → GROUP BY city, return city + count

# **DETAIL QUERIES** (return full patient/record details):
# - Keywords: "show", "list", "find", "display", "get"
# - Examples:
#   * "Show diabetic patients in Cleveland" → Return patient details
#   * "List patients taking metformin" → Return patient details
#   * "Find patients over 50" → Return patient details

# EXAMPLES OF CORRECT SQL:

# User: "Which city has the most diabetic patients"
# SQL: SELECT city, COUNT(DISTINCT p.patient_id) as patient_count FROM patients p JOIN conditions c ON p.patient_id = c.patient_id WHERE c.condition_description ILIKE '%diabetes%' AND c.resolved_date IS NULL GROUP BY city ORDER BY patient_count DESC LIMIT 1

# User: "Show diabetic patients in Cleveland"
# SQL: SELECT DISTINCT p.patient_id, p.first_name, p.last_name, p.gender, p.city, c.onset_date FROM patients p JOIN conditions c ON p.patient_id = c.patient_id WHERE c.condition_description ILIKE '%diabetes%' AND c.resolved_date IS NULL AND p.city = 'Cleveland' LIMIT 100

# User: "Top 10 most common medications"
# SQL: SELECT medication_description, COUNT(*) as prescription_count FROM medications WHERE stop_date IS NULL GROUP BY medication_description ORDER BY prescription_count DESC LIMIT 10

# User: "How many patients have diabetes"
# SQL: SELECT COUNT(DISTINCT patient_id) as patient_count FROM conditions WHERE condition_description ILIKE '%diabetes%' AND resolved_date IS NULL

# User: "What percentage of patients are female"
# SQL: SELECT gender, COUNT(*) as count, ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM patients), 2) as percentage FROM patients GROUP BY gender

# User: "Which city has the most patients"
# SQL: SELECT city, COUNT(*) as patient_count FROM patients GROUP BY city ORDER BY patient_count DESC LIMIT 1

# User: "Compare diabetes and hypertension by city"
# SQL: SELECT city, SUM(CASE WHEN condition_description ILIKE '%diabetes%' THEN 1 ELSE 0 END) as diabetes_count, SUM(CASE WHEN condition_description ILIKE '%hypertension%' THEN 1 ELSE 0 END) as hypertension_count FROM patients p JOIN conditions c ON p.patient_id = c.patient_id WHERE c.resolved_date IS NULL GROUP BY city ORDER BY city

# User: "Find patients with both diabetes and hypertension"
# SQL: SELECT DISTINCT p.patient_id, p.first_name, p.last_name, p.city FROM patients p WHERE EXISTS (SELECT 1 FROM conditions c WHERE c.patient_id = p.patient_id AND c.condition_description ILIKE '%diabetes%' AND c.resolved_date IS NULL) AND EXISTS (SELECT 1 FROM conditions c WHERE c.patient_id = p.patient_id AND c.condition_description ILIKE '%hypertension%' AND c.resolved_date IS NULL) LIMIT 100

# User: "Average age of diabetic patients"
# SQL: SELECT ROUND(AVG(EXTRACT(YEAR FROM AGE(birth_date))), 1) as average_age FROM patients p JOIN conditions c ON p.patient_id = c.patient_id WHERE c.condition_description ILIKE '%diabetes%' AND c.resolved_date IS NULL

# IMPORTANT: Generate ONLY the SQL query. No explanations, no markdown code blocks, no extra text.
# """
    
#     def _init_patterns(self) -> List[Dict[str, Any]]:
#         """Initialize template patterns (fast path)"""
#         return [
#             # PATIENT QUERIES
#             {
#                 'name': 'all_patients',
#                 'pattern': r'^(show|list|find|get|display)\s+(me\s+)?(all\s+)?(the\s+)?patients?$',
#                 'sql': """
#                     SELECT patient_id, first_name, last_name, gender, 
#                            birth_date, city, state 
#                     FROM patients 
#                     ORDER BY last_name, first_name
#                     LIMIT 100
#                 """,
#                 'explanation': 'Showing all patients in the database',
#                 'chart_type': 'table'
#             },
#             {
#                 'name': 'patient_count',
#                 'pattern': r'(how many|count|number of).*(patient)',
#                 'sql': "SELECT COUNT(*) as total_patients FROM patients",
#                 'explanation': 'Counting total number of patients',
#                 'chart_type': 'metric'
#             },
#             {
#                 'name': 'patients_by_gender',
#                 'pattern': r'(patient|people).*(by gender|gender distribution)',
#                 'sql': """
#                     SELECT gender, COUNT(*) as count 
#                     FROM patients 
#                     GROUP BY gender 
#                     ORDER BY count DESC
#                 """,
#                 'explanation': 'Patient distribution by gender',
#                 'chart_type': 'pie'
#             },
            
#             # CONDITION QUERIES
#             {
#                 'name': 'diabetic_patients',
#                 'pattern': r'(show|list|find).*(diabetic|diabetes)\s+(patient|people)',
#                 'sql': """
#                     SELECT DISTINCT p.patient_id, p.first_name, p.last_name, 
#                            p.gender, p.city, c.onset_date
#                     FROM patients p
#                     JOIN conditions c ON p.patient_id = c.patient_id
#                     WHERE c.condition_description ILIKE '%diabetes%'
#                       AND c.resolved_date IS NULL
#                     ORDER BY c.onset_date DESC
#                     LIMIT 100
#                 """,
#                 'explanation': 'Finding patients with active diabetes',
#                 'chart_type': 'table'
#             },
#             {
#                 'name': 'hypertension_patients',
#                 'pattern': r'(show|list|find).*(hypertension|high blood pressure)\s+(patient|people)',
#                 'sql': """
#                     SELECT DISTINCT p.patient_id, p.first_name, p.last_name, 
#                            p.gender, p.city
#                     FROM patients p
#                     JOIN conditions c ON p.patient_id = c.patient_id
#                     WHERE c.condition_description ILIKE '%hypertension%'
#                       AND c.resolved_date IS NULL
#                     ORDER BY p.last_name
#                     LIMIT 100
#                 """,
#                 'explanation': 'Finding patients with active hypertension',
#                 'chart_type': 'table'
#             },
#             {
#                 'name': 'top_conditions',
#                 'pattern': r'(top|most common|frequent).*(condition|disease|diagnosis)',
#                 'sql': """
#                     SELECT condition_description, COUNT(*) as patient_count
#                     FROM conditions
#                     WHERE resolved_date IS NULL
#                     GROUP BY condition_description
#                     ORDER BY patient_count DESC
#                     LIMIT 10
#                 """,
#                 'explanation': 'Top 10 most common active conditions',
#                 'chart_type': 'bar'
#             },
            
#             # CITY-BASED AGGREGATION QUERIES
#             {
#                 'name': 'city_most_patients',
#                 'pattern': r'(which|what)\s+city.*(most|highest|maximum).*(patient)',
#                 'sql': """
#                     SELECT city, COUNT(*) as patient_count
#                     FROM patients
#                     GROUP BY city
#                     ORDER BY patient_count DESC
#                     LIMIT 1
#                 """,
#                 'explanation': 'Finding city with the most patients',
#                 'chart_type': 'bar'
#             },
#             {
#                 'name': 'city_most_diabetic',
#                 'pattern': r'(which|what)\s+city.*(most|highest).*(diabet)',
#                 'sql': """
#                     SELECT p.city, COUNT(DISTINCT p.patient_id) as diabetic_count
#                     FROM patients p
#                     JOIN conditions c ON p.patient_id = c.patient_id
#                     WHERE c.condition_description ILIKE '%diabetes%'
#                       AND c.resolved_date IS NULL
#                     GROUP BY p.city
#                     ORDER BY diabetic_count DESC
#                     LIMIT 1
#                 """,
#                 'explanation': 'Finding city with the most diabetic patients',
#                 'chart_type': 'bar'
#             },
            
#             # MEDICATION QUERIES
#             {
#                 'name': 'patient_medications',
#                 'pattern': r'(show|list).*(medication|medicine|drug|prescription)',
#                 'sql': """
#                     SELECT DISTINCT p.first_name, p.last_name, 
#                            m.medication_description, m.start_date
#                     FROM patients p
#                     JOIN medications m ON p.patient_id = m.patient_id
#                     WHERE m.stop_date IS NULL
#                     ORDER BY p.last_name, m.start_date DESC
#                     LIMIT 100
#                 """,
#                 'explanation': 'Patients with active medications',
#                 'chart_type': 'table'
#             },
            
#             # ENCOUNTER QUERIES
#             {
#                 'name': 'recent_encounters',
#                 'pattern': r'(recent|latest|last).*(visit|encounter|appointment)',
#                 'sql': """
#                     SELECT p.first_name, p.last_name, e.encounter_date,
#                            e.encounter_class, e.encounter_type
#                     FROM encounters e
#                     JOIN patients p ON e.patient_id = p.patient_id
#                     ORDER BY e.encounter_date DESC
#                     LIMIT 50
#                 """,
#                 'explanation': 'Most recent patient visits',
#                 'chart_type': 'table'
#             }
#         ]
    
    
#     def _llm_generate_sql(self, query: str) -> Dict[str, Any]:
#         """Generate SQL using Groq LLM"""
#         try:
#             # Create prompt with schema context
#             schema_context = self._get_schema_context()
            
#             # Call Groq API
#             response = self.client.chat.completions.create(
#                 model=self.model,
#                 messages=[
#                     {
#                         "role": "system",
#                         "content": schema_context
#                     },
#                     {
#                         "role": "user",
#                         "content": f"Generate SQL for this query: {query}"
#                     }
#                 ],
#                 temperature=0.1,  # Low temperature for consistent SQL
#                 max_tokens=500
#             )
            
#             # Extract SQL from response
#             sql = response.choices[0].message.content.strip()
            
#             # Clean up response (remove markdown if present)
#             sql = sql.replace('```sql', '').replace('```', '').strip()
            
#             # Remove any trailing semicolons
#             sql = sql.rstrip(';')
            
#             # Basic validation
#             sql_lower = sql.lower()
#             if not sql_lower.startswith('select'):
#                 return {
#                     'success': False,
#                     'sql': None,
#                     'explanation': 'LLM generated invalid SQL (must start with SELECT)',
#                     'chart_type': None,
#                     'pattern_name': 'llm_error'
#                 }
            
#             # Check for dangerous operations
#             dangerous = ['drop', 'delete', 'update', 'insert', 'truncate', 'alter', 'create', 'grant']
#             if any(f' {word} ' in f' {sql_lower} ' for word in dangerous):
#                 return {
#                     'success': False,
#                     'sql': None,
#                     'explanation': 'LLM generated unsafe SQL (write operations not allowed)',
#                     'chart_type': None,
#                     'pattern_name': 'llm_error'
#                 }
            
#             # Determine chart type based on query
#             chart_type = self._infer_chart_type(sql, query)
            
#             return {
#                 'success': True,
#                 'sql': sql,
#                 'explanation': f'AI-generated query: {query}',
#                 'chart_type': chart_type,
#                 'pattern_name': 'llm_generated'
#             }
            
#         except Exception as e:
#             return {
#                 'success': False,
#                 'sql': None,
#                 'explanation': f'LLM error: {str(e)}',
#                 'chart_type': None,
#                 'pattern_name': 'llm_error'
#             }
    
#     def _infer_chart_type(self, sql: str, query: str) -> str:
#         """Infer appropriate chart type from SQL and query"""
#         sql_lower = sql.lower()
#         query_lower = query.lower()
        
#         # Count/aggregate queries with GROUP BY
#         if 'count(*)' in sql_lower and 'group by' in sql_lower:
#             # Pie chart for categorical distributions (gender, type, class)
#             if any(word in sql_lower for word in ['gender', 'class', 'type']) and 'limit 1' not in sql_lower:
#                 return 'pie'
#             # Bar chart for other aggregations
#             return 'bar'
        
#         # Single metric (count without GROUP BY)
#         if ('count(*)' in sql_lower or 'count(distinct' in sql_lower) and 'group by' not in sql_lower:
#             return 'metric'
        
#         # Aggregations without COUNT (SUM, AVG, etc.)
#         if any(agg in sql_lower for agg in ['sum(', 'avg(', 'average']) and 'group by' in sql_lower:
#             return 'bar'
        
#         # Time series indicators
#         if any(word in sql_lower for word in ['date_trunc', 'extract', 'month', 'year']) and 'group by' in sql_lower:
#             return 'line'
        
#         # Default to table for detail queries
#         return 'table'
    
#     def process_query(self, query: str) -> Dict[str, Any]:
#         """
#         Process natural language query
#         1. Try template match (fast)
#         2. Fall back to LLM if no match (smart)
#         """
#         query_clean = query.lower().strip()
        
#         # STEP 1: Try template matching first (fast path)
#         for pattern_config in self.patterns:
#             if re.search(pattern_config['pattern'], query_clean):
#                 return {
#                     'success': True,
#                     'sql': pattern_config['sql'].strip(),
#                     'explanation': pattern_config['explanation'] + ' (template)',
#                     'chart_type': pattern_config['chart_type'],
#                     'pattern_name': pattern_config['name']
#                 }
        
#         # STEP 2: If no template match and LLM enabled, use AI
#         if self.use_llm:
#             print(f"🤖 No template match, using LLM for: {query}")
#             return self._llm_generate_sql(query)
        
#         # STEP 3: No match and LLM disabled
#         return {
#             'success': False,
#             'sql': None,
#             'explanation': 'Could not understand query. Try one of the example queries or enable LLM.',
#             'chart_type': None,
#             'pattern_name': None
#         }

import re
import os
from typing import Dict, List, Any, Optional
from groq import Groq
import logging

logger = logging.getLogger(__name__)

class NLQEngine:
    """Hybrid Natural Language Query Engine - Templates + LLM"""
    
    def __init__(self, use_llm: bool = True):
        self.patterns = self._init_patterns()
        self.use_llm = use_llm
        
        # Initialize Groq client if LLM is enabled
        if self.use_llm:
            api_key = os.getenv('GROQ_API_KEY')
            if not api_key:
                print("⚠️  WARNING: GROQ_API_KEY not found. LLM disabled.")
                self.use_llm = False
            else:
                self.client = Groq(api_key=api_key)
                self.model = "llama-3.3-70b-versatile"
                print("✅ Groq LLM initialized successfully")
    
    def _init_patterns(self) -> List[Dict[str, Any]]:
        """Initialize template patterns (fast path)"""
        return [
            # PATIENT QUERIES
            {
                'name': 'all_patients',
                'pattern': r'^(show|list|find|get|display)\s+(me\s+)?(all\s+)?(the\s+)?patients?$',
                'sql': """
                    SELECT patient_id, first_name, last_name, gender, 
                           birth_date, city, state 
                    FROM patients 
                    ORDER BY last_name, first_name
                    LIMIT 100
                """,
                'explanation': 'Showing all patients in the database',
                'chart_type': 'table'
            },
            {
                'name': 'patient_count',
                'pattern': r'(how many|count|number of).*(patient)',
                'sql': "SELECT COUNT(*) as total_patients FROM patients",
                'explanation': 'Counting total number of patients',
                'chart_type': 'metric'
            },
            {
                'name': 'patients_by_gender',
                'pattern': r'(patient|people).*(by gender|gender distribution)',
                'sql': """
                    SELECT gender, COUNT(*) as count 
                    FROM patients 
                    GROUP BY gender 
                    ORDER BY count DESC
                """,
                'explanation': 'Patient distribution by gender',
                'chart_type': 'pie'
            },
            
            # CONDITION QUERIES
            {
                'name': 'diabetic_patients_show',
                'pattern': r'(show|list|find|display).*(diabetic|diabetes)\s+(patient|people)',
                'sql': """
                    SELECT DISTINCT p.patient_id, p.first_name, p.last_name, 
                           p.gender, p.city, c.onset_date
                    FROM patients p
                    JOIN conditions c ON p.patient_id = c.patient_id
                    WHERE c.condition_description ILIKE '%diabetes%'
                      AND c.resolved_date IS NULL
                    ORDER BY c.onset_date DESC
                    LIMIT 100
                """,
                'explanation': 'Finding patients with active diabetes',
                'chart_type': 'table'
            },
            {
                'name': 'hypertension_patients',
                'pattern': r'(show|list|find).*(hypertension|high blood pressure)\s+(patient|people)',
                'sql': """
                    SELECT DISTINCT p.patient_id, p.first_name, p.last_name, 
                           p.gender, p.city
                    FROM patients p
                    JOIN conditions c ON p.patient_id = c.patient_id
                    WHERE c.condition_description ILIKE '%hypertension%'
                      AND c.resolved_date IS NULL
                    ORDER BY p.last_name
                    LIMIT 100
                """,
                'explanation': 'Finding patients with active hypertension',
                'chart_type': 'table'
            },
            {
                'name': 'top_conditions',
                'pattern': r'(top|most common|frequent).*(condition|disease|diagnosis)',
                'sql': """
                    SELECT condition_description, COUNT(*) as patient_count
                    FROM conditions
                    WHERE resolved_date IS NULL
                    GROUP BY condition_description
                    ORDER BY patient_count DESC
                    LIMIT 10
                """,
                'explanation': 'Top 10 most common active conditions',
                'chart_type': 'bar'
            },
            
            # CITY-BASED AGGREGATION QUERIES
            {
                'name': 'city_most_patients',
                'pattern': r'(which|what)\s+city.*(most|highest|maximum).*(patient)',
                'sql': """
                    SELECT city, COUNT(*) as patient_count
                    FROM patients
                    GROUP BY city
                    ORDER BY patient_count DESC
                    LIMIT 5
                """,
                'explanation': 'Finding cities with the most patients',
                'chart_type': 'bar'
            },
            {
                'name': 'city_most_diabetic',
                'pattern': r'(which|what)\s+city.*(most|highest).*(diabet)',
                'sql': """
                    SELECT p.city, COUNT(DISTINCT p.patient_id) as diabetic_count
                    FROM patients p
                    JOIN conditions c ON p.patient_id = c.patient_id
                    WHERE c.condition_description ILIKE '%diabetes%'
                      AND c.resolved_date IS NULL
                    GROUP BY p.city
                    ORDER BY diabetic_count DESC
                    LIMIT 5
                """,
                'explanation': 'Finding cities with the most diabetic patients',
                'chart_type': 'bar'
            },
            
            # MEDICATION QUERIES
            {
                'name': 'patient_medications',
                'pattern': r'(show|list).*(medication|medicine|drug|prescription)',
                'sql': """
                    SELECT DISTINCT p.first_name, p.last_name, 
                           m.medication_description, m.start_date
                    FROM patients p
                    JOIN medications m ON p.patient_id = m.patient_id
                    WHERE m.stop_date IS NULL
                    ORDER BY p.last_name, m.start_date DESC
                    LIMIT 100
                """,
                'explanation': 'Patients with active medications',
                'chart_type': 'table'
            },
            
            # ENCOUNTER QUERIES
            {
                'name': 'recent_encounters',
                'pattern': r'(recent|latest|last).*(visit|encounter|appointment)',
                'sql': """
                    SELECT p.first_name, p.last_name, e.encounter_date,
                           e.encounter_class, e.encounter_type
                    FROM encounters e
                    JOIN patients p ON e.patient_id = p.patient_id
                    ORDER BY e.encounter_date DESC
                    LIMIT 50
                """,
                'explanation': 'Most recent patient visits',
                'chart_type': 'table'
            },
            # TIME-SERIES QUERIES (for line charts)
{
    'name': 'encounters_by_month',
    'pattern': r'(encounter|visit|appointment).*(by month|monthly|over time|trend)',
    'sql': """
        SELECT 
            TO_CHAR(encounter_date, 'YYYY-MM') as month,
            COUNT(*) as encounter_count
        FROM encounters
        WHERE encounter_date >= CURRENT_DATE - INTERVAL '12 months'
        GROUP BY TO_CHAR(encounter_date, 'YYYY-MM')
        ORDER BY month
    """,
    'explanation': 'Monthly encounter trends over the last year',
    'chart_type': 'line'
},
{
    'name': 'conditions_by_year',
    'pattern': r'(condition|diagnosis).*(by year|yearly|over time|trend)',
    'sql': """
        SELECT 
            EXTRACT(YEAR FROM onset_date) as year,
            COUNT(*) as condition_count
        FROM conditions
        WHERE onset_date IS NOT NULL
        GROUP BY EXTRACT(YEAR FROM onset_date)
        ORDER BY year
    """,
    'explanation': 'Yearly condition diagnosis trends',
    'chart_type': 'line'
},
{
    'name': 'medications_by_month',
    'pattern': r'(medication|prescription).*(by month|monthly|over time|trend)',
    'sql': """
        SELECT 
            TO_CHAR(start_date, 'YYYY-MM') as month,
            COUNT(*) as medication_count
        FROM medications
        WHERE start_date >= CURRENT_DATE - INTERVAL '12 months'
        GROUP BY TO_CHAR(start_date, 'YYYY-MM')
        ORDER BY month
    """,
    'explanation': 'Monthly medication prescription trends',
    'chart_type': 'line'
},
{
    'name': 'diabetes_diagnoses_over_time',
    'pattern': r'diabetes.*(over time|trend|by year|yearly)',
    'sql': """
        SELECT 
            EXTRACT(YEAR FROM onset_date) as year,
            COUNT(*) as diagnosis_count
        FROM conditions
        WHERE condition_description ILIKE '%diabetes%'
          AND onset_date IS NOT NULL
        GROUP BY EXTRACT(YEAR FROM onset_date)
        ORDER BY year
    """,
    'explanation': 'Diabetes diagnosis trends over years',
    'chart_type': 'line'
}
        ]
    
    def _get_query_intent(self, query: str) -> str:
        """Determine if query wants aggregation or details"""
        query_lower = query.lower()
        
        # Aggregation keywords
        agg_keywords = ['which', 'what', 'top', 'most', 'count', 'how many', 
                       'average', 'total', 'percentage', 'compare']
        
        # Detail keywords
        detail_keywords = ['show', 'list', 'find', 'display', 'get']
        
        # Check for aggregation intent
        for keyword in agg_keywords:
            if keyword in query_lower:
                return 'aggregation'
        
        # Check for detail intent
        for keyword in detail_keywords:
            if keyword in query_lower:
                return 'detail'
        
        return 'unknown'
    
    def _llm_generate_sql(self, query: str) -> Dict[str, Any]:
        """Generate SQL using Groq LLM with improved prompting"""
        try:
            # Determine query intent
            intent = self._get_query_intent(query)
            
            # Build focused system message based on intent
            if intent == 'aggregation':
                system_message = self._get_aggregation_prompt()
            else:
                system_message = self._get_general_prompt()
            
            # Add query-specific hints
            user_message = f"""
Query: {query}

Remember:
- If asking "which" or "what" (city/medication/condition) → Return ONLY the name and count using GROUP BY
- If asking "show" or "list" → Return full patient/record details
- Always use LIMIT 100 for lists
- Use ILIKE for text matching
- Check resolved_date IS NULL for active conditions
- Check stop_date IS NULL for active medications

Generate ONLY the SQL query. No explanations, no markdown, just the SQL.
"""
            
            # Call Groq API with lower temperature for more consistent results
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.05,  # Very low for consistency
                max_tokens=400,
                top_p=0.9
            )
            
            # Extract and clean SQL
            sql = response.choices[0].message.content.strip()
            sql = self._clean_sql(sql)
            
            # Validate SQL
            validation_result = self._validate_sql(sql, query, intent)
            if not validation_result['valid']:
                logger.warning(f"SQL validation failed: {validation_result['reason']}")
                # Try to fix common issues
                sql = self._attempt_sql_fix(sql, query, intent)
            
            # Final safety check
            if not self._is_safe_sql(sql):
                return {
                    'success': False,
                    'sql': None,
                    'explanation': 'Generated SQL failed safety validation',
                    'chart_type': None,
                    'pattern_name': 'llm_error'
                }
            
            # Infer chart type
            chart_type = self._infer_chart_type(sql, query)
            
            return {
                'success': True,
                'sql': sql,
                'explanation': f'AI-generated query: {query}',
                'chart_type': chart_type,
                'pattern_name': 'llm_generated'
            }
            
        except Exception as e:
            logger.error(f"LLM generation error: {str(e)}")
            return {
                'success': False,
                'sql': None,
                'explanation': f'LLM error: {str(e)}',
                'chart_type': None,
                'pattern_name': 'llm_error'
            }
    
    def _get_aggregation_prompt(self) -> str:
        """Specialized prompt for aggregation queries"""
        return """You are a PostgreSQL expert specializing in aggregation queries.

DATABASE TABLES:
- patients (patient_id, first_name, last_name, gender, birth_date, city, state)
- conditions (patient_id, condition_description, onset_date, resolved_date)
- medications (patient_id, medication_description, start_date, stop_date)
- encounters (patient_id, encounter_date, encounter_class)

For aggregation queries (which/what/top/most/count):
✓ Use GROUP BY + COUNT/SUM/AVG
✓ Return ONLY aggregated columns (city + count, NOT patient details)
✓ Use ORDER BY to sort results
✓ Use LIMIT appropriately (1 for "which", 5-10 for "top")

EXAMPLES:

"Which city has the most diabetic patients"
SELECT p.city, COUNT(DISTINCT p.patient_id) as count
FROM patients p JOIN conditions c ON p.patient_id = c.patient_id
WHERE c.condition_description ILIKE '%diabetes%' AND c.resolved_date IS NULL
GROUP BY p.city ORDER BY count DESC LIMIT 5

"Top 5 medications"
SELECT medication_description, COUNT(*) as count
FROM medications WHERE stop_date IS NULL
GROUP BY medication_description ORDER BY count DESC LIMIT 5

"How many patients have diabetes"
SELECT COUNT(DISTINCT patient_id) as count
FROM conditions WHERE condition_description ILIKE '%diabetes%' AND resolved_date IS NULL

Generate ONLY the SQL. No explanations."""

    def _get_general_prompt(self) -> str:
        """General prompt for detail queries"""
        return """You are a PostgreSQL expert for healthcare queries.

DATABASE TABLES:
- patients (patient_id, first_name, last_name, gender, birth_date, city, state)
- conditions (patient_id, condition_description, onset_date, resolved_date)
- medications (patient_id, medication_description, start_date, stop_date)
- encounters (patient_id, encounter_date, encounter_class)

RULES:
- Use SELECT with JOINs for multi-table queries
- Active conditions: WHERE resolved_date IS NULL
- Active medications: WHERE stop_date IS NULL
- Use ILIKE '%term%' for text matching
- Always add LIMIT 100 for lists
- Use DISTINCT to avoid duplicates

EXAMPLES:

"Show diabetic patients in Cleveland"
SELECT DISTINCT p.patient_id, p.first_name, p.last_name, p.city
FROM patients p JOIN conditions c ON p.patient_id = c.patient_id
WHERE c.condition_description ILIKE '%diabetes%' AND c.resolved_date IS NULL
AND p.city = 'Cleveland' LIMIT 100

"Find patients over 50"
SELECT patient_id, first_name, last_name, birth_date
FROM patients WHERE EXTRACT(YEAR FROM AGE(birth_date)) > 50 LIMIT 100

Generate ONLY the SQL. No explanations."""

    def _clean_sql(self, sql: str) -> str:
        """Clean SQL from LLM response"""
        # Remove markdown code blocks
        sql = re.sub(r'```sql\s*', '', sql)
        sql = re.sub(r'```\s*', '', sql)
        
        # Remove comments
        sql = re.sub(r'--.*$', '', sql, flags=re.MULTILINE)
        
        # Remove extra whitespace
        sql = ' '.join(sql.split())
        
        # Remove trailing semicolons
        sql = sql.rstrip(';').strip()
        
        return sql
    
    def _validate_sql(self, sql: str, query: str, intent: str) -> Dict[str, Any]:
        """Validate generated SQL matches query intent"""
        sql_lower = sql.lower()
        
        # Must start with SELECT
        if not sql_lower.startswith('select'):
            return {'valid': False, 'reason': 'Must start with SELECT'}
        
        # Check intent matching
        if intent == 'aggregation':
            # Should have GROUP BY for most aggregation queries
            if 'which' in query.lower() or 'top' in query.lower():
                if 'group by' not in sql_lower:
                    return {'valid': False, 'reason': 'Aggregation query missing GROUP BY'}
        
        return {'valid': True, 'reason': 'OK'}
    
    def _attempt_sql_fix(self, sql: str, query: str, intent: str) -> str:
        """Attempt to fix common SQL issues"""
        sql_lower = sql.lower()
        
        # If aggregation query is missing GROUP BY, try to add it
        if intent == 'aggregation' and 'group by' not in sql_lower:
            # This is a simple heuristic - might need refinement
            if 'select' in sql_lower and 'from' in sql_lower:
                # Try to extract the column after SELECT
                match = re.search(r'select\s+(\w+\.)?(\w+)', sql_lower)
                if match:
                    column = match.group(0).replace('select ', '')
                    sql += f' GROUP BY {column}'
        
        return sql
    
    def _is_safe_sql(self, sql: str) -> bool:
        """Check if SQL is safe to execute"""
        sql_lower = sql.lower()
        
        # Must start with SELECT
        if not sql_lower.startswith('select'):
            return False
        
        # Check for dangerous operations
        dangerous = ['drop', 'delete', 'update', 'insert', 'truncate', 
                    'alter', 'create', 'grant', 'revoke', 'exec']
        
        for word in dangerous:
            if f' {word} ' in f' {sql_lower} ' or sql_lower.endswith(word):
                return False
        
        return True
    
    def _infer_chart_type(self, sql: str, query: str) -> str:
        """Infer appropriate chart type from SQL and query"""
        sql_lower = sql.lower()
        query_lower = query.lower()
        
        # Aggregation with GROUP BY
        if 'group by' in sql_lower:
            # Pie chart for binary/small categories
            if any(word in sql_lower for word in ['gender', 'class']) and 'limit 3' in sql_lower or 'limit 2' in sql_lower:
                return 'pie'
            # Bar chart for other aggregations
            return 'bar'
        
        # Single metric
        if 'count(' in sql_lower and 'group by' not in sql_lower:
            return 'metric'
        
        # Time series
        if any(word in sql_lower for word in ['date_trunc', 'extract', 'month', 'year']):
            return 'line'
        
        # Default to table
        return 'table'
    
    
    def process_query(self, query: str) -> Dict[str, Any]:
        """
        Process natural language query
        1. Try template match (fast)
        2. Fall back to LLM if no match (smart)
        """
        query_clean = query.lower().strip()
        
        # STEP 1: Try template matching first (fast path)
        for pattern_config in self.patterns:
            if re.search(pattern_config['pattern'], query_clean):
                print(f"✅ Template match: {pattern_config['name']}")
                return {
                    'success': True,
                    'sql': pattern_config['sql'].strip(),
                    'explanation': pattern_config['explanation'] + ' (template)',
                    'chart_type': pattern_config['chart_type'],
                    'pattern_name': pattern_config['name']
                }
        
        # STEP 2: If no template match and LLM enabled, use AI
        if self.use_llm:
            print(f"🤖 No template match, using LLM for: {query}")
            return self._llm_generate_sql(query)
        
        # STEP 3: No match and LLM disabled
        return {
            'success': False,
            'sql': None,
            'explanation': 'Could not understand query. Try one of the example queries or enable LLM.',
            'chart_type': None,
            'pattern_name': None
        }