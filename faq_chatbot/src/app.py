import streamlit as st
import sys
import os
import uuid
import time

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.chatbot_engine import HiddenCurriculumChatbot, ConversationContext
from src.feedback_manager import FeedbackManager
from src.analytics_engine import AnalyticsEngine

# Page configuration
st.set_page_config(
    page_title="Hidden Curriculum FAQ Chatbot - Enhanced",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern UI
st.markdown("""
<style>
    /* Main styling */
    .main {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    
    /* Header styling */
    .header-container {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .header-title {
        color: white;
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
        text-align: center;
    }
    
    .header-subtitle {
        color: #e0e7ff;
        font-size: 1.1rem;
        text-align: center;
        margin-top: 0.5rem;
    }
    
    /* Chat message styling */
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 20px 20px 5px 20px;
        margin: 1rem 0;
        margin-left: 20%;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }
    
    .bot-message {
        background: white;
        color: #1f2937;
        padding: 1rem 1.5rem;
        border-radius: 20px 20px 20px 5px;
        margin: 1rem 0;
        margin-right: 20%;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        border-left: 4px solid #667eea;
    }
    
    .confidence-badge {
        display: inline-block;
        background: #e0e7ff;
        color: #5b21b6;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-top: 0.5rem;
    }
    
    .suggestion-box {
        background: #f3f4f6;
        padding: 1rem;
        border-radius: 10px;
        margin-top: 0.5rem;
        border-left: 3px solid #10b981;
    }
    
    /* Info box styling */
    .info-box {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
        border-left: 4px solid #10b981;
    }
    
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
        text-align: center;
    }
    
    /* Button styling */
    .stButton>button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: 600;
        border-radius: 10px;
        border: none;
        padding: 0.5rem 2rem;
        transition: transform 0.2s;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(102, 126, 234, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# Initialize chatbot and managers
@st.cache_resource
def load_chatbot():
    """Load and cache the chatbot instance"""
    data_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'hidden_curriculum_faqs.csv')
    return HiddenCurriculumChatbot(data_path=data_path, confidence_threshold=0.2)

@st.cache_resource
def load_feedback_manager():
    """Load and cache the feedback manager"""
    feedback_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'feedback_data.csv')
    return FeedbackManager(storage_path=feedback_path)

@st.cache_resource
def load_analytics_engine():
    """Load and cache the analytics engine"""
    analytics_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'query_logs.csv')
    return AnalyticsEngine(log_path=analytics_path)

chatbot = load_chatbot()
feedback_manager = load_feedback_manager()
analytics_engine = load_analytics_engine()

# Initialize session state
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

if 'conversation_context' not in st.session_state:
    st.session_state.conversation_context = ConversationContext(max_history=5)

if 'session_id' not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if 'selected_category' not in st.session_state:
    st.session_state.selected_category = "All Categories"

if 'show_analytics' not in st.session_state:
    st.session_state.show_analytics = False

# Header
st.markdown("""
<div class="header-container">
    <h1 class="header-title">🎓 Hidden Curriculum FAQ Chatbot</h1>
    <p class="header-subtitle">Enhanced with Multi-Turn Dialogue, Feedback & Analytics</p>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### 📚 About This Chatbot")
    st.markdown(f"""
    **Enhanced Features:**
    - 🔄 Multi-turn conversation context
    - 👍 User feedback system
    - 📊 Analytics dashboard
    - 🗂️ {chatbot.get_faq_count()} FAQs across 9 categories
    
    **Categories:**
    - 📧 Professional Communication
    - 👨‍🏫 Academic Behavior
    - ⏰ Time Management & Resources
    - 💼 Career Preparation
    - 🏠 Student Life & Support
    - 💰 Financial Aid & Scholarships
    - 🏘️ Housing & Campus Life
    - 🧘 Health & Wellness
    - 💻 Technology & Tools
    """)
    
    st.markdown("---")
    
    # Category filter
    st.markdown("### 🗂️ Filter by Category")
    categories = ["All Categories"] + chatbot.get_categories()
    selected_category = st.selectbox(
        "Choose a category:",
        categories,
        key="category_filter"
    )
    st.session_state.selected_category = selected_category
    
    st.markdown("---")
    
    # Analytics toggle
    if st.button("📊 View Analytics Dashboard"):
        st.session_state.show_analytics = not st.session_state.show_analytics
    
    st.markdown("---")
    
    # Clear buttons
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Clear Chat"):
            st.session_state.chat_history = []
            st.session_state.conversation_context.clear()
            st.rerun()
    
    with col2:
        if st.button("🔄 New Session"):
            st.session_state.chat_history = []
            st.session_state.conversation_context.clear()
            st.session_state.session_id = str(uuid.uuid4())
            st.rerun()
    
    st.markdown("---")
    
    # Conversation context display
    if len(st.session_state.conversation_context.get_history()) > 0:
        st.markdown("### 🧠 Conversation Context")
        st.markdown(f"**Active exchanges:** {len(st.session_state.conversation_context.get_history())}")
        keywords = st.session_state.conversation_context.get_context_keywords()
        if keywords:
            st.markdown(f"**Context keywords:** {', '.join(keywords[:5])}")
    
    st.markdown("---")
    
    # Statistics
    stats = feedback_manager.get_statistics()
    metrics = analytics_engine.get_performance_metrics()
    
    st.markdown("### 📈 Quick Stats")
    st.metric("Total Queries", metrics['total_queries'])
    st.metric("Success Rate", f"{metrics['success_rate']:.1f}%")
    if stats['total_feedback'] > 0:
        st.metric("Satisfaction", f"{stats['satisfaction_rate']:.1f}%")

# Main content area
if st.session_state.show_analytics:
    # Analytics Dashboard
    st.markdown("## 📊 Analytics Dashboard")
    
    # Performance metrics
    metrics = analytics_engine.get_performance_metrics()
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Total Queries", metrics['total_queries'])
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Avg Confidence", f"{metrics['avg_confidence']:.2f}")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Success Rate", f"{metrics['success_rate']:.1f}%")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Avg Response Time", f"{metrics['avg_response_time_ms']:.0f}ms")
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Insights
    st.markdown("### 💡 AI-Generated Insights")
    insights = analytics_engine.generate_insights()
    for insight in insights:
        st.info(insight)
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🔥 Top Questions")
        top_questions = analytics_engine.get_top_questions(10)
        if not top_questions.empty:
            st.dataframe(top_questions, use_container_width=True)
        else:
            st.info("No data yet")
    
    with col2:
        st.markdown("### 📂 Category Popularity")
        category_stats = analytics_engine.get_category_popularity()
        if not category_stats.empty:
            st.dataframe(category_stats, use_container_width=True)
        else:
            st.info("No data yet")
    
    st.markdown("---")
    
    # Low confidence queries
    st.markdown("### ⚠️ Questions Needing Attention")
    low_conf = analytics_engine.get_low_confidence_queries(threshold=0.3)
    if not low_conf.empty:
        st.dataframe(low_conf, use_container_width=True)
        st.caption("These questions had low confidence scores and may need new FAQs")
    else:
        st.success("All queries are being matched with good confidence!")
    
    # Export button
    if st.button("📥 Export Analytics Report"):
        report = analytics_engine.export_analytics_report()
        st.success("Analytics report exported to data/analytics_report.json")
        st.json(report)

else:
    # Chat Interface
    st.markdown("### 💬 Ask Your Question")
    
    # Display chat history
    if st.session_state.chat_history:
        for idx, chat in enumerate(st.session_state.chat_history):
            # User message
            st.markdown(f'<div class="user-message"><strong>You:</strong> {chat["user"]}</div>', unsafe_allow_html=True)
            
            # Bot message with confidence
            confidence_pct = chat['confidence'] * 100
            bot_response = f'''
            <div class="bot-message">
                <strong>🤖 Chatbot:</strong><br/>
                {chat["bot"]}
                <div class="confidence-badge">Confidence: {confidence_pct:.1f}%</div>
            </div>
            '''
            st.markdown(bot_response, unsafe_allow_html=True)
            
            # Follow-up suggestions
            if chat.get('suggestions') and len(chat['suggestions']) > 0:
                suggestions_html = '<div class="suggestion-box"><strong>💡 Related questions:</strong><ul>'
                for suggestion in chat['suggestions'][:3]:
                    suggestions_html += f'<li>{suggestion}</li>'
                suggestions_html += '</ul></div>'
                st.markdown(suggestions_html, unsafe_allow_html=True)
            
            # Feedback buttons
            if f"feedback_{idx}" not in st.session_state:
                col1, col2, col3 = st.columns([1, 1, 8])
                with col1:
                    if st.button("👍", key=f"thumbs_up_{idx}"):
                        feedback_manager.record_feedback(
                            question=chat['user'],
                            answer_id=chat.get('faq_id'),
                            rating=1,
                            confidence_score=chat['confidence'],
                            session_id=st.session_state.session_id
                        )
                        st.session_state[f"feedback_{idx}"] = "positive"
                        st.success("Thanks for the feedback!")
                        st.rerun()
                
                with col2:
                    if st.button("👎", key=f"thumbs_down_{idx}"):
                        feedback_manager.record_feedback(
                            question=chat['user'],
                            answer_id=chat.get('faq_id'),
                            rating=0,
                            confidence_score=chat['confidence'],
                            session_id=st.session_state.session_id
                        )
                        st.session_state[f"feedback_{idx}"] = "negative"
                        st.warning("Thanks for the feedback! We'll work on improving this.")
                        st.rerun()
            else:
                feedback_type = st.session_state[f"feedback_{idx}"]
                if feedback_type == "positive":
                    st.success("✅ You found this helpful")
                else:
                    st.info("📝 Feedback recorded")
    else:
        # Welcome message
        st.markdown("""
        <div class="info-box">
            <h4>👋 Welcome to the Enhanced FAQ Chatbot!</h4>
            <p>I'm here to help you understand the hidden curriculum of college life with advanced features:</p>
            <ul>
                <li><strong>Multi-turn dialogue:</strong> I remember our conversation context</li>
                <li><strong>Smart suggestions:</strong> Get related questions after each answer</li>
                <li><strong>Feedback system:</strong> Rate responses to help improve</li>
                <li><strong>50+ FAQs:</strong> Covering 9 categories of college life</li>
            </ul>
            <p><strong>Try asking:</strong> "How do I email a professor?" or browse by category in the sidebar!</p>
        </div>
        """, unsafe_allow_html=True)
    
    # User input
    with st.form(key='question_form', clear_on_submit=True):
        user_input = st.text_input(
            "Type your question here:",
            placeholder="e.g., How do I apply for financial aid?",
            label_visibility="collapsed"
        )
        submit_button = st.form_submit_button("Send 🚀")
    
    if submit_button and user_input:
        # Get response from chatbot with context
        start_time = time.time()
        
        with st.spinner('🤔 Thinking...'):
            answer, confidence, faq_id, suggestions = chatbot.get_response(
                user_input, 
                context=st.session_state.conversation_context
            )
        
        response_time = (time.time() - start_time) * 1000  # Convert to ms
        
        # Add to conversation context
        st.session_state.conversation_context.add_exchange(
            question=user_input,
            answer=answer,
            confidence=confidence,
            matched_faq_id=faq_id
        )
        
        # Log query for analytics
        category = "Unknown"
        if faq_id is not None and faq_id >= 0:
            if 'category' in chatbot.df.columns:
                category = chatbot.df.iloc[faq_id]['category']
        
        analytics_engine.log_query(
            question=user_input,
            matched_faq_id=faq_id,
            confidence=confidence,
            category=category,
            session_id=st.session_state.session_id,
            response_time_ms=response_time
        )
        
        # Add to chat history
        st.session_state.chat_history.append({
            'user': user_input,
            'bot': answer,
            'confidence': confidence,
            'faq_id': faq_id,
            'suggestions': suggestions
        })
        
        # Rerun to display new message
        st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #6b7280; font-size: 0.9rem;">
    <p>🎯 Enhanced with Multi-Turn Dialogue, Feedback & Analytics | AI Internship Project</p>
    <p>Empowering students with 50+ FAQs across 9 categories 🚀</p>
</div>
""", unsafe_allow_html=True)
