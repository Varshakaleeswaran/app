# \ud83d\ude80 HOW TO RUN THE CHATBOT

## Quick Start (3 Steps)

### Step 1: Navigate to Project
```bash
cd /app/faq_chatbot
```

### Step 2: Install Dependencies (if not already installed)
```bash
pip install -r requirements.txt
```

### Step 3: Run the Application

**Option A - Web Interface (Recommended)**
```bash
streamlit run src/app.py
```
Then open your browser to: `http://localhost:8501`

**Option B - Command Line Test**
```bash
python -c "
from src.chatbot_engine import HiddenCurriculumChatbot

# Initialize chatbot
chatbot = HiddenCurriculumChatbot('data/hidden_curriculum_faqs.csv')

# Test queries
queries = [
    'How do I email a professor?',
    'What are office hours?',
    'internship tips'
]

for query in queries:
    answer, confidence = chatbot.get_response(query)
    print(f'\nQ: {query}')
    print(f'Confidence: {confidence*100:.1f}%')
    print(f'A: {answer[:150]}...\n')
"
```

---

## Troubleshooting

### NLTK Data Missing
If you see NLTK errors, download data manually:
```bash
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet')"
```

### Port Already in Use
If port 8501 is busy, use a different port:
```bash
streamlit run src/app.py --server.port 8502
```

### Import Errors
Make sure you're in the correct directory:
```bash
pwd  # Should show: /app/faq_chatbot
ls   # Should show: data/ src/ docs/ requirements.txt
```

---

## What to Expect

### Web Interface Features:
- \ud83d\udcac Modern chat interface
- \ud83d\udcca Confidence scoring for each answer
- \ud83d\udcda Example questions in sidebar
- \ud83d\uddd1\ufe0f Clear chat history button
- \ud83c\udfa8 Professional gradient design

### Sample Interactions:

**Query**: "How do I email a professor?"  
**Confidence**: 73.6%  
**Answer**: Detailed guidance on professional email etiquette

**Query**: "What are office hours?"  
**Confidence**: 77.5%  
**Answer**: Explanation of office hours and how to use them

**Query**: "internship tips"  
**Confidence**: 46.7%  
**Answer**: Information about how internships work

**Query**: "random gibberish"  
**Confidence**: 0.0%  
**Answer**: Fallback message with topic suggestions

---

## Documentation

After running the app, read the comprehensive documentation:

- **PROJECT_SUMMARY.md** - Quick overview and key features
- **docs/README.md** - Complete guide with architecture
- **docs/INTERNSHIP_REPORT.md** - Full academic report
- **docs/VIVA_QUESTIONS.md** - Interview preparation (40+ Q&A)
- **docs/SOCIAL_IMPACT.md** - Educational equity analysis
- **docs/RESUME_POINTS.md** - Career materials
- **TESTING_REPORT.md** - Validation results

---

## Success Criteria

You'll know it's working when:
- \u2705 Streamlit interface loads without errors
- \u2705 You can type questions and get relevant answers
- \u2705 Confidence scores are displayed
- \u2705 Chat history is maintained
- \u2705 Example questions work correctly

---

## Need Help?

1. Check **PROJECT_SUMMARY.md** for common questions
2. Review **TESTING_REPORT.md** to see expected behavior
3. Read inline code comments in `src/chatbot_engine.py`
4. Verify all dependencies are installed: `pip list | grep -E "streamlit|nltk|scikit-learn|pandas"`

---

**Good luck! The chatbot is ready to use! \ud83c\udf93\ud83d\ude80**
