from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine, text
from typing import List, Dict, Any, Optional
import time
import os
from datetime import datetime
from dotenv import load_dotenv

from nlq_engine import NLQEngine

# Load environment variables from .env file
load_dotenv()

# Database setup from environment variable
DATABASE_URL = os.getenv('DATABASE_URL')

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args={"sslmode": "require"}
)

# Initialize FastAPI
app = FastAPI(
    title="Healthcare NLQ API",
    version="2.0.0",
    description="Natural Language Query API for Healthcare Data with AI-powered SQL generation"
)

# Initialize NLQ Engine with LLM enabled
try:
    nlq_engine = NLQEngine(use_llm=True)
    print("✅ NLQ Engine initialized with LLM support")
except Exception as e:
    print(f"⚠️  NLQ Engine initialized without LLM: {e}")
    nlq_engine = NLQEngine(use_llm=False)

# CORS Configuration - Allow frontend to access API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# PYDANTIC MODELS (Request/Response Schemas)
# ============================================================================

class QueryRequest(BaseModel):
    """Request model for NLQ queries"""
    query: str
    user_id: str = "demo-user"

class QueryResponse(BaseModel):
    """Response model for NLQ queries"""
    success: bool
    data: Optional[List[Dict[str, Any]]] = None
    sql: Optional[str] = None
    explanation: str
    row_count: int = 0
    execution_time_ms: Optional[int] = None
    chart_type: Optional[str] = None
    pattern_name: Optional[str] = None
    error: Optional[str] = None

class StatsResponse(BaseModel):
    """Response model for database statistics"""
    patients: int
    encounters: int
    active_conditions: int
    active_medications: int
    observations: int
    total_queries: int = 0

class QueryHistoryItem(BaseModel):
    """Model for query history items"""
    history_id: int
    query_text: str
    generated_sql: Optional[str]
    executed_at: str
    result_count: Optional[int]
    execution_time_ms: Optional[int]
    success: bool
    error_message: Optional[str]

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/")
def read_root():
    """Health check endpoint"""
    return {
        "message": "Healthcare NLQ API is running",
        "version": "2.0.0",
        "status": "healthy",
        "features": {
            "nlq_engine": "active",
            "llm_support": nlq_engine.use_llm,
            "database": "connected"
        },
        "endpoints": {
            "stats": "/api/stats",
            "query": "/api/query",
            "history": "/api/query-history",
            "docs": "/docs"
        }
    }

@app.get("/api/health")
def health_check():
    """Detailed health check"""
    try:
        # Test database connection
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        
        return {
            "status": "healthy",
            "database": "connected",
            "llm": "enabled" if nlq_engine.use_llm else "disabled",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {str(e)}")

@app.get("/api/stats", response_model=StatsResponse)
def get_stats():
    """Get database statistics for dashboard"""
    try:
        with engine.connect() as conn:
            stats = {}
            
            # Patient count
            result = conn.execute(text("SELECT COUNT(*) FROM patients"))
            stats['patients'] = result.scalar()
            
            # Encounter count
            result = conn.execute(text("SELECT COUNT(*) FROM encounters"))
            stats['encounters'] = result.scalar()
            
            # Active conditions count
            result = conn.execute(text(
                "SELECT COUNT(*) FROM conditions WHERE resolved_date IS NULL"
            ))
            stats['active_conditions'] = result.scalar()
            
            # Active medications count
            result = conn.execute(text(
                "SELECT COUNT(*) FROM medications WHERE stop_date IS NULL"
            ))
            stats['active_medications'] = result.scalar()
            
            # Observations count
            result = conn.execute(text("SELECT COUNT(*) FROM observations"))
            stats['observations'] = result.scalar()
            
            # Query history count
            try:
                result = conn.execute(text("SELECT COUNT(*) FROM query_history"))
                stats['total_queries'] = result.scalar()
            except:
                stats['total_queries'] = 0
            
            return StatsResponse(**stats)
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.post("/api/query", response_model=QueryResponse)
def execute_query(request: QueryRequest):
    """
    Process natural language query and return results
    
    This endpoint:
    1. Processes natural language using NLQ engine (templates or LLM)
    2. Executes generated SQL
    3. Returns results with metadata
    4. Logs query to history
    """
    start_time = time.time()
    
    # Validate input
    if not request.query or not request.query.strip():
        return QueryResponse(
            success=False,
            explanation="Query cannot be empty",
            error="Empty query"
        )
    
    try:
        # STEP 1: Process query through NLQ engine
        print(f"📝 Processing query: {request.query}")
        nlq_result = nlq_engine.process_query(request.query)
        
        if not nlq_result['success']:
            # Log failed query
            try:
                with engine.connect() as conn:
                    conn.execute(text("""
                        INSERT INTO query_history 
                        (user_id, query_text, success, error_message)
                        VALUES (:user_id, :query_text, FALSE, :error_message)
                    """), {
                        'user_id': request.user_id,
                        'query_text': request.query,
                        'error_message': nlq_result['explanation']
                    })
                    conn.commit()
            except:
                pass  # Don't fail if history logging fails
            
            return QueryResponse(
                success=False,
                explanation=nlq_result['explanation'],
                error="No matching query pattern found"
            )
        
        # STEP 2: Execute SQL
        print(f"🔍 Executing SQL: {nlq_result['sql'][:100]}...")
        
        with engine.connect() as conn:
            result = conn.execute(text(nlq_result['sql']))
            
            # Convert to list of dictionaries
            columns = result.keys()
            data = [dict(zip(columns, row)) for row in result.fetchall()]
            
            # Serialize dates and other non-JSON types
            for row in data:
                for key, value in row.items():
                    if hasattr(value, 'isoformat'):
                        row[key] = value.isoformat()
                    elif isinstance(value, (bytes, bytearray)):
                        row[key] = str(value)
            
            execution_time = int((time.time() - start_time) * 1000)
            
            print(f"✅ Query executed successfully: {len(data)} rows in {execution_time}ms")
            
            # STEP 3: Log successful query to history
            try:
                conn.execute(text("""
                    INSERT INTO query_history 
                    (user_id, query_text, generated_sql, result_count, execution_time_ms, success)
                    VALUES (:user_id, :query_text, :generated_sql, :result_count, :execution_time_ms, TRUE)
                """), {
                    'user_id': request.user_id,
                    'query_text': request.query,
                    'generated_sql': nlq_result['sql'],
                    'result_count': len(data),
                    'execution_time_ms': execution_time
                })
                conn.commit()
            except Exception as log_error:
                print(f"⚠️  Failed to log query history: {log_error}")
                # Don't fail the request if logging fails
            
            # STEP 4: Return results
            return QueryResponse(
                success=True,
                data=data,
                sql=nlq_result['sql'],
                explanation=nlq_result['explanation'],
                row_count=len(data),
                execution_time_ms=execution_time,
                chart_type=nlq_result.get('chart_type', 'table'),
                pattern_name=nlq_result.get('pattern_name')
            )
            
    except Exception as e:
        execution_time = int((time.time() - start_time) * 1000)
        error_message = str(e)
        
        print(f"❌ Query execution error: {error_message}")
        
        # Log error to query history
        try:
            with engine.connect() as conn:
                conn.execute(text("""
                    INSERT INTO query_history 
                    (user_id, query_text, generated_sql, success, error_message, execution_time_ms)
                    VALUES (:user_id, :query_text, :generated_sql, FALSE, :error_message, :execution_time_ms)
                """), {
                    'user_id': request.user_id,
                    'query_text': request.query,
                    'generated_sql': nlq_result.get('sql', '') if 'nlq_result' in locals() else '',
                    'error_message': error_message,
                    'execution_time_ms': execution_time
                })
                conn.commit()
        except:
            pass  # Don't fail if history logging fails
        
        return QueryResponse(
            success=False,
            explanation="Error executing query",
            error=error_message,
            execution_time_ms=execution_time
        )

@app.get("/api/query-history")
def get_query_history(
    limit: int = 20,
    user_id: Optional[str] = None,
    success_only: bool = False
):
    """
    Get recent query history
    
    Parameters:
    - limit: Number of queries to return (default 20, max 100)
    - user_id: Filter by user (optional)
    - success_only: Only return successful queries (default False)
    """
    try:
        # Validate limit
        if limit > 100:
            limit = 100
        if limit < 1:
            limit = 20
        
        # Build query
        query = """
            SELECT 
                history_id,
                user_id,
                query_text,
                generated_sql,
                executed_at,
                result_count,
                execution_time_ms,
                success,
                error_message
            FROM query_history
            WHERE 1=1
        """
        
        params = {'limit': limit}
        
        if user_id:
            query += " AND user_id = :user_id"
            params['user_id'] = user_id
        
        if success_only:
            query += " AND success = TRUE"
        
        query += " ORDER BY executed_at DESC LIMIT :limit"
        
        with engine.connect() as conn:
            result = conn.execute(text(query), params)
            
            columns = result.keys()
            data = [dict(zip(columns, row)) for row in result.fetchall()]
            
            # Serialize dates
            for row in data:
                if row['executed_at']:
                    row['executed_at'] = row['executed_at'].isoformat()
            
            return data
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching query history: {str(e)}")

@app.delete("/api/query-history/{history_id}")
def delete_query_history(history_id: int):
    """Delete a specific query from history"""
    try:
        with engine.connect() as conn:
            result = conn.execute(
                text("DELETE FROM query_history WHERE history_id = :history_id"),
                {'history_id': history_id}
            )
            conn.commit()
            
            if result.rowcount == 0:
                raise HTTPException(status_code=404, detail="Query history not found")
            
            return {"message": "Query history deleted successfully"}
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting query history: {str(e)}")

@app.get("/api/analytics/popular-queries")
def get_popular_queries(limit: int = 10):
    """Get most popular queries"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT 
                    query_text,
                    COUNT(*) as query_count,
                    AVG(execution_time_ms) as avg_execution_time,
                    SUM(CASE WHEN success THEN 1 ELSE 0 END)::float / COUNT(*) * 100 as success_rate
                FROM query_history
                GROUP BY query_text
                ORDER BY query_count DESC
                LIMIT :limit
            """), {'limit': limit})
            
            columns = result.keys()
            data = [dict(zip(columns, row)) for row in result.fetchall()]
            
            return data
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching analytics: {str(e)}")

@app.get("/api/analytics/performance")
def get_performance_stats():
    """Get query performance statistics"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT 
                    COUNT(*) as total_queries,
                    SUM(CASE WHEN success THEN 1 ELSE 0 END) as successful_queries,
                    SUM(CASE WHEN success THEN 0 ELSE 1 END) as failed_queries,
                    AVG(execution_time_ms) as avg_execution_time,
                    MIN(execution_time_ms) as min_execution_time,
                    MAX(execution_time_ms) as max_execution_time,
                    AVG(result_count) as avg_result_count
                FROM query_history
                WHERE success = TRUE
            """))
            
            row = result.fetchone()
            
            if row:
                return {
                    'total_queries': row[0] or 0,
                    'successful_queries': row[1] or 0,
                    'failed_queries': row[2] or 0,
                    'avg_execution_time_ms': round(row[3], 2) if row[3] else 0,
                    'min_execution_time_ms': row[4] or 0,
                    'max_execution_time_ms': row[5] or 0,
                    'avg_result_count': round(row[6], 2) if row[6] else 0
                }
            
            return {
                'total_queries': 0,
                'successful_queries': 0,
                'failed_queries': 0,
                'avg_execution_time_ms': 0,
                'min_execution_time_ms': 0,
                'max_execution_time_ms': 0,
                'avg_result_count': 0
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching performance stats: {str(e)}")

@app.get("/api/example-queries")
def get_example_queries():
    """Get list of example queries for UI"""
    return {
        "template_queries": [
            "Show me all patients",
            "How many patients",
            "Show diabetic patients",
            "List patients with hypertension",
            "Top 10 conditions",
            "Show patient medications",
            "Recent patient visits",
            "Patient distribution by gender"
        ],
        "llm_queries": [
            "Find patients with cancer in Cleveland",
            "Show female patients over 50 with diabetes",
            "Which city has the most patients with heart disease",
            "List patients taking more than 3 medications",
            "Compare diabetes prevalence by city"
        ] if nlq_engine.use_llm else []
    }

# ============================================================================
# STARTUP EVENT
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    print("=" * 60)
    print("🏥 HEALTHCARE NLQ API STARTING UP")
    print("=" * 60)
    print(f"Version: 2.0.0")
    print(f"Database: {DATABASE_URL.split('@')[1] if '@' in DATABASE_URL else 'configured'}")
    print(f"LLM Support: {'✅ Enabled' if nlq_engine.use_llm else '❌ Disabled'}")
    print(f"CORS Enabled: ✅ localhost:5173, localhost:3000")
    print("=" * 60)
    
    # Test database connection
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("✅ Database connection successful")
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
    
    print("=" * 60)
    print("🚀 API Ready at http://localhost:8000")
    print("📚 Documentation at http://localhost:8000/docs")
    print("=" * 60)

# ============================================================================
# RUN SERVER (for development)
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=8000,
        log_level="info"
    )
