from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
import sys
import os
from datetime import datetime

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.chatbot_engine import HiddenCurriculumChatbot, ConversationContext
from src.feedback_manager import FeedbackManager
from src.analytics_engine import AnalyticsEngine

# Initialize FastAPI app
app = FastAPI(
    title="Hidden Curriculum Chatbot API",
    description="REST API for the Hidden Curriculum FAQ Chatbot with NLP capabilities",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize chatbot and managers
data_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'hidden_curriculum_faqs.csv')
feedback_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'feedback_data.csv')
analytics_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'query_logs.csv')

chatbot = HiddenCurriculumChatbot(data_path=data_path)
feedback_manager = FeedbackManager(storage_path=feedback_path)
analytics_engine = AnalyticsEngine(log_path=analytics_path)

# In-memory conversation contexts (in production, use Redis or database)
conversation_contexts = {}

# Pydantic models
class QueryRequest(BaseModel):
    question: str = Field(..., description="User's question")
    session_id: Optional[str] = Field(None, description="Session identifier for context")
    use_context: bool = Field(True, description="Whether to use conversation context")

class QueryResponse(BaseModel):
    answer: str
    confidence: float
    matched_faq_id: Optional[int]
    follow_up_suggestions: List[str]
    timestamp: str
    session_id: Optional[str]

class FeedbackRequest(BaseModel):
    question: str
    answer_id: Optional[int]
    rating: int = Field(..., ge=0, le=1, description="0 for thumbs down, 1 for thumbs up")
    comment: Optional[str] = None
    confidence_score: Optional[float] = None
    session_id: Optional[str] = None

class CategoryResponse(BaseModel):
    categories: List[str]
    total_count: int

class FAQItem(BaseModel):
    question: str
    answer: str
    category: str

class FAQListResponse(BaseModel):
    faqs: List[FAQItem]
    count: int

class AnalyticsResponse(BaseModel):
    total_queries: int
    avg_confidence: float
    success_rate: float
    satisfaction_rate: float
    insights: List[str]

# API Endpoints

@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "message": "Hidden Curriculum Chatbot API",
        "version": "2.0.0",
        "endpoints": {
            "query": "/api/chat/query",
            "categories": "/api/chat/categories",
            "faqs": "/api/chat/faqs/{category}",
            "feedback": "/api/chat/feedback",
            "analytics": "/api/chat/analytics"
        }
    }

@app.post("/api/chat/query", response_model=QueryResponse)
async def query_chatbot(request: QueryRequest):
    """
    Process a chatbot query with optional conversation context.
    
    Args:
        request: QueryRequest with question and optional session_id
        
    Returns:
        QueryResponse with answer, confidence, and suggestions
    """
    try:
        # Get or create conversation context
        context = None
        if request.use_context and request.session_id:
            if request.session_id not in conversation_contexts:
                conversation_contexts[request.session_id] = ConversationContext()
            context = conversation_contexts[request.session_id]
        
        # Get response from chatbot
        answer, confidence, faq_id, suggestions = chatbot.get_response(
            request.question,
            context=context
        )
        
        # Update context
        if context:
            context.add_exchange(
                question=request.question,
                answer=answer,
                confidence=confidence,
                matched_faq_id=faq_id
            )
        
        # Log query
        category = "Unknown"
        if faq_id is not None and faq_id >= 0:
            if 'category' in chatbot.df.columns:
                category = chatbot.df.iloc[faq_id]['category']
        
        analytics_engine.log_query(
            question=request.question,
            matched_faq_id=faq_id,
            confidence=confidence,
            category=category,
            session_id=request.session_id
        )
        
        return QueryResponse(
            answer=answer,
            confidence=confidence,
            matched_faq_id=faq_id,
            follow_up_suggestions=suggestions,
            timestamp=datetime.now().isoformat(),
            session_id=request.session_id
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/chat/categories", response_model=CategoryResponse)
async def get_categories():
    """
    Get all available FAQ categories.
    
    Returns:
        CategoryResponse with list of categories
    """
    try:
        categories = chatbot.get_categories()
        return CategoryResponse(
            categories=categories,
            total_count=len(categories)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/chat/faqs/{category}", response_model=FAQListResponse)
async def get_faqs_by_category(category: str):
    """
    Get all FAQs in a specific category.
    
    Args:
        category: Category name
        
    Returns:
        FAQListResponse with list of FAQs
    """
    try:
        faqs_df = chatbot.get_faqs_by_category(category)
        
        if faqs_df.empty:
            return FAQListResponse(faqs=[], count=0)
        
        faqs = [
            FAQItem(
                question=row['question'],
                answer=row['answer'],
                category=row['category'] if 'category' in row else 'Unknown'
            )
            for _, row in faqs_df.iterrows()
        ]
        
        return FAQListResponse(faqs=faqs, count=len(faqs))
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/chat/faqs", response_model=FAQListResponse)
async def get_all_faqs():
    """
    Get all FAQs in the database.
    
    Returns:
        FAQListResponse with all FAQs
    """
    try:
        faqs = [
            FAQItem(
                question=row['question'],
                answer=row['answer'],
                category=row['category'] if 'category' in row else 'Unknown'
            )
            for _, row in chatbot.df.iterrows()
        ]
        
        return FAQListResponse(faqs=faqs, count=len(faqs))
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat/feedback")
async def submit_feedback(feedback: FeedbackRequest):
    """
    Submit user feedback for a chatbot response.
    
    Args:
        feedback: FeedbackRequest with rating and optional comment
        
    Returns:
        Success message
    """
    try:
        feedback_manager.record_feedback(
            question=feedback.question,
            answer_id=feedback.answer_id,
            rating=feedback.rating,
            comment=feedback.comment,
            confidence_score=feedback.confidence_score,
            session_id=feedback.session_id
        )
        
        return {"message": "Feedback recorded successfully", "status": "success"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/chat/analytics", response_model=AnalyticsResponse)
async def get_analytics(admin_token: Optional[str] = Header(None)):
    """
    Get analytics data (admin only in production).
    
    Args:
        admin_token: Admin authentication token (optional for demo)
        
    Returns:
        AnalyticsResponse with statistics and insights
    """
    try:
        # In production, verify admin_token here
        
        metrics = analytics_engine.get_performance_metrics()
        feedback_stats = feedback_manager.get_statistics()
        insights = analytics_engine.generate_insights()
        
        return AnalyticsResponse(
            total_queries=metrics['total_queries'],
            avg_confidence=metrics['avg_confidence'],
            success_rate=metrics['success_rate'],
            satisfaction_rate=feedback_stats['satisfaction_rate'],
            insights=insights
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/chat/context/{session_id}")
async def clear_context(session_id: str):
    """
    Clear conversation context for a session.
    
    Args:
        session_id: Session identifier
        
    Returns:
        Success message
    """
    try:
        if session_id in conversation_contexts:
            conversation_contexts[session_id].clear()
            return {"message": "Context cleared successfully", "session_id": session_id}
        else:
            return {"message": "No context found for session", "session_id": session_id}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/chat/health")
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        Health status
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "faq_count": chatbot.get_faq_count(),
        "categories": len(chatbot.get_categories())
    }

# Run with: uvicorn chatbot_api:app --reload
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
