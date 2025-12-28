import streamlit as st
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.chatbot_engine import HiddenCurriculumChatbot

# Page configuration
st.set_page_config(
    page_title="Hidden Curriculum FAQ Chatbot",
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
    
    /* Info box styling */
    .info-box {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
        border-left: 4px solid #10b981;
    }
    
    /* Sidebar styling */
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #f9fafb 0%, #f3f4f6 100%);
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

# Initialize chatbot
@st.cache_resource
def load_chatbot():
    """Load and cache the chatbot instance"""
    data_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'hidden_curriculum_faqs.csv')
    return HiddenCurriculumChatbot(data_path=data_path, confidence_threshold=0.2)

chatbot = load_chatbot()

# Initialize session state for chat history
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

# Header
st.markdown("""
<div class="header-container">
    <h1 class="header-title">🎓 Hidden Curriculum FAQ Chatbot</h1>
    <p class="header-subtitle">Your AI-powered guide to unwritten college rules and professional success</p>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### 📚 About This Chatbot")
    st.markdown("""
    This AI-powered chatbot helps college freshers, especially first-generation students, 
    understand the **hidden curriculum** - unwritten rules about:
    
    - 📧 Professional communication
    - 👨‍🏫 Interacting with professors
    - 💼 Internships & career prep
    - 📖 Academic expectations
    - 🤝 Networking & soft skills
    - ⏰ Time management
    """)
    
    st.markdown("---")
    st.markdown("### 🔧 Technical Details")
    st.markdown("""
    **AI Techniques Used:**
    - NLP Text Preprocessing (NLTK)
    - TF-IDF Vectorization
    - Cosine Similarity Matching
    - Confidence Scoring
    """)
    
    st.markdown("---")
    if st.button("🗑️ Clear Chat History"):
        st.session_state.chat_history = []
        st.rerun()
    
    st.markdown("---")
    st.markdown("### 💡 Example Questions")
    example_questions = [
        "How do I email a professor?",
        "What are office hours?",
        "How do internships work?",
        "How do I manage my time?",
        "What is academic integrity?"
    ]
    for eq in example_questions:
        if st.button(eq, key=f"example_{eq}"):
            # Add to chat history
            answer, confidence = chatbot.get_response(eq)
            st.session_state.chat_history.append({
                'user': eq,
                'bot': answer,
                'confidence': confidence
            })
            st.rerun()

# Main chat interface
st.markdown("### 💬 Ask Your Question")

# Display chat history
if st.session_state.chat_history:
    for chat in st.session_state.chat_history:
        # User message
        st.markdown(f'<div class="user-message"><strong>You:</strong> {chat["user"]}</div>', unsafe_allow_html=True)
        
        # Bot message with confidence
        confidence_pct = chat['confidence'] * 100
        st.markdown(f'''
        <div class="bot-message">
            <strong>🤖 Chatbot:</strong><br/>
            {chat["bot"]}
            <div class="confidence-badge">Confidence: {confidence_pct:.1f}%</div>
        </div>
        ''', unsafe_allow_html=True)
else:
    # Welcome message
    st.markdown("""
    <div class="info-box">
        <h4>👋 Welcome!</h4>
        <p>I'm here to help you understand the hidden curriculum of college life. 
        Ask me anything about professional communication, academic expectations, internships, or student life!</p>
        <p><strong>Try asking:</strong> "How do I address my professor?" or click an example question in the sidebar.</p>
    </div>
    """, unsafe_allow_html=True)

# User input
with st.form(key='question_form', clear_on_submit=True):
    user_input = st.text_input(
        "Type your question here:",
        placeholder="e.g., How do I prepare for a career fair?",
        label_visibility="collapsed"
    )
    submit_button = st.form_submit_button("Send 🚀")

if submit_button and user_input:
    # Get response from chatbot
    with st.spinner('🤔 Thinking...'):
        answer, confidence = chatbot.get_response(user_input)
    
    # Add to chat history
    st.session_state.chat_history.append({
        'user': user_input,
        'bot': answer,
        'confidence': confidence
    })
    
    # Rerun to display new message
    st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #6b7280; font-size: 0.9rem;">
    <p>🎯 Built with NLP, TF-IDF, and Cosine Similarity | An AI Internship Project</p>
    <p>Empowering first-generation students with knowledge for academic success 🚀</p>
</div>
""", unsafe_allow_html=True)
