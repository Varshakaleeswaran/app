# 🎓 Hidden Curriculum FAQ Chatbot

## Project Overview

The **Hidden Curriculum FAQ Chatbot** is an AI-powered Natural Language Processing (NLP) application designed to help college freshers—especially first-generation and underrepresented students—navigate the unwritten rules of academic and professional life.

### What is the Hidden Curriculum?

The hidden curriculum refers to unwritten, unofficial rules and expectations that are not explicitly taught in textbooks or classrooms, such as:

- How to communicate professionally with professors
- Understanding and using office hours effectively
- Professional email etiquette
- Preparing for internships and career fairs
- Time management and study strategies
- Academic integrity and plagiarism
- Networking and soft skills development
- Navigating classroom expectations

These unspoken norms can create barriers for students who don't have access to this knowledge through family or social networks.

---

## Why This Project?

### Problem Statement

Many college freshers, particularly first-generation students, struggle with the hidden curriculum. They may not know:
- How to properly address professors
- When and how to ask for help
- How internships really work
- What employers expect beyond grades

This knowledge gap can lead to missed opportunities, lower academic performance, and reduced confidence.

### Solution

This chatbot provides instant, accessible answers to common questions about the hidden curriculum. It uses advanced NLP techniques to understand user queries and match them with the most relevant answers from a curated FAQ database.

### Uniqueness

1. **Focused Domain**: Specifically targets the hidden curriculum gap
2. **AI-Powered**: Uses TF-IDF and cosine similarity (not hardcoded rules)
3. **Beginner-Friendly**: Clean interface with confidence scoring
4. **Educational Equity**: Designed to support underrepresented students
5. **Internship-Ready**: Demonstrates practical AI/NLP concepts

---

## Features

✅ **NLP-Based Query Processing**
- Text preprocessing with NLTK (tokenization, lemmatization, stopword removal)
- Intelligent question matching using machine learning

✅ **TF-IDF Vectorization**
- Converts questions into numerical feature vectors
- Captures importance of terms across the FAQ dataset

✅ **Cosine Similarity Matching**
- Finds the most semantically similar FAQ question
- Returns confidence score for transparency

✅ **Modern Chat Interface**
- Built with Streamlit for easy interaction
- Professional UI with gradient styling
- Chat history and example questions

✅ **Fallback Handling**
- Confidence threshold to detect uncertain matches
- Helpful suggestions when query is unclear

✅ **Comprehensive FAQ Database**
- 30 carefully crafted question-answer pairs
- Covers all major hidden curriculum topics

---

## Technologies Used

| Technology | Purpose |
|------------|--------|
| **Python 3.8+** | Programming language |
| **NLTK** | Natural Language Processing (tokenization, lemmatization, stopwords) |
| **Scikit-learn** | TF-IDF vectorization and cosine similarity |
| **Pandas** | Data handling and CSV processing |
| **NumPy** | Numerical computations |
| **Streamlit** | Web-based user interface |

---

## Project Structure

```
faq_chatbot/
│
├── data/
│   └── hidden_curriculum_faqs.csv      # FAQ dataset (30 Q&A pairs)
│
├── src/
│   ├── chatbot_engine.py               # Core NLP and similarity logic
│   └── app.py                          # Streamlit UI application
│
├── docs/
│   ├── README.md                       # This file
│   ├── INTERNSHIP_REPORT.md           # Detailed academic report
│   ├── SOCIAL_IMPACT.md               # Social impact analysis
│   ├── VIVA_QUESTIONS.md              # Interview preparation
│   └── RESUME_POINTS.md               # Resume bullet points
│
├── requirements.txt                    # Python dependencies
└── .streamlit/
    └── config.toml                     # Streamlit configuration
```

---

## How It Works

### System Architecture

```
┌─────────────────┐
│  User Query     │
│  "How do I      │
│  email prof?"   │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────┐
│  Text Preprocessing (NLTK)      │
│  • Lowercase conversion          │
│  • Tokenization                  │
│  • Stopword removal              │
│  • Lemmatization                 │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  TF-IDF Vectorization            │
│  • Convert text to numeric       │
│  • Feature extraction            │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  Cosine Similarity Calculation   │
│  • Compare with FAQ questions    │
│  • Find best match               │
│  • Calculate confidence score    │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  Response Generation             │
│  • Return answer if confident    │
│  • Suggest rephrase if uncertain │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────┐
│  Display Answer │
│  + Confidence % │
└─────────────────┘
```

### Step-by-Step Process

1. **Data Loading**: Load FAQ dataset from CSV file
2. **Preprocessing**: Clean and normalize text using NLP techniques
3. **Vectorization**: Convert all FAQ questions to TF-IDF vectors
4. **User Input**: Accept user's question through chat interface
5. **Query Processing**: Preprocess user query with same NLP pipeline
6. **Similarity Calculation**: Compute cosine similarity between query and all FAQs
7. **Best Match Selection**: Identify FAQ with highest similarity score
8. **Confidence Check**: Verify score meets minimum threshold
9. **Response Delivery**: Display answer with confidence percentage

---

## Installation & Setup

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Clone or Download Project

```bash
# If using git
git clone <repository-url>
cd faq_chatbot

# Or simply extract the zip file
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Download NLTK Data

The application will automatically download required NLTK data on first run, but you can manually download it:

```python
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet'); nltk.download('punkt_tab')"
```

### Step 4: Run the Application

```bash
cd src
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`

---

## Usage Guide

### Basic Usage

1. **Start the Application**: Run `streamlit run app.py`
2. **Ask a Question**: Type your question in the input box
3. **View Answer**: See the response with confidence score
4. **Continue Conversation**: Ask follow-up questions

### Tips for Best Results

- Ask clear, specific questions
- Use natural language (the chatbot understands variations)
- Check example questions in the sidebar
- Higher confidence scores (>70%) indicate stronger matches

### Example Interactions

**User**: "How should I talk to my professor?"
**Bot**: [Returns answer about professional communication with professors]
**Confidence**: 85%

**User**: "internship tips"
**Bot**: [Returns answer about how internships work]
**Confidence**: 72%

---

## Key NLP Concepts Demonstrated

### 1. Text Preprocessing

**Purpose**: Clean and standardize text for better analysis

**Techniques Used**:
- **Tokenization**: Breaking text into words
- **Lowercase Conversion**: Standardizing case
- **Stopword Removal**: Eliminating common words ("the", "is", "a")
- **Lemmatization**: Reducing words to root form ("running" → "run")

### 2. TF-IDF (Term Frequency-Inverse Document Frequency)

**Purpose**: Convert text to numerical features that capture word importance

**How it works**:
- **TF (Term Frequency)**: How often a word appears in a document
- **IDF (Inverse Document Frequency)**: How unique a word is across all documents
- **TF-IDF Score**: TF × IDF (high score = important and unique)

**Why it matters**: Common words get low scores, distinctive words get high scores

### 3. Cosine Similarity

**Purpose**: Measure how similar two text vectors are

**Formula**: 
```
cosine_similarity = (A · B) / (||A|| × ||B||)
```

**Range**: 0 (completely different) to 1 (identical)

**Interpretation**:
- 0.8-1.0: Very similar
- 0.5-0.8: Moderately similar
- 0.2-0.5: Somewhat related
- 0.0-0.2: Not similar

---

## Dataset Details

### FAQ Categories

1. **Professional Communication** (7 questions)
   - Email etiquette, addressing professors, formal writing

2. **Academic Behavior** (6 questions)
   - Class participation, attendance, assignments, academic integrity

3. **Time Management & Resources** (5 questions)
   - Scheduling, office hours, getting help, study strategies

4. **Career Preparation** (8 questions)
   - Internships, networking, resumes, career fairs, soft skills

5. **Student Life** (4 questions)
   - Organizations, work-life balance, imposter syndrome, first-gen resources

### Data Quality

- **Total FAQs**: 30 question-answer pairs
- **Average Answer Length**: 150-200 words
- **Tone**: Professional, supportive, actionable
- **Accuracy**: Verified against university guidelines and career resources

---

## Testing & Validation

### Manual Testing Checklist

- [x] Exact FAQ question match
- [x] Paraphrased question match
- [x] Keyword-based query
- [x] Multi-word query
- [x] Unrelated query (fallback test)
- [x] Confidence score accuracy
- [x] UI responsiveness
- [x] Chat history functionality

### Sample Test Cases

| Input Query | Expected Topic | Confidence |
|-------------|----------------|------------|
| "How to email professor?" | Email etiquette | >80% |
| "office hours" | Office hours usage | >70% |
| "career fair prep" | Career fair preparation | >75% |
| "xyz random text" | Fallback message | <20% |

---

## Limitations & Future Scope

### Current Limitations

1. **Fixed Dataset**: Limited to 30 pre-defined FAQs
2. **No Context Memory**: Each query is independent
3. **Single-turn Responses**: No multi-turn conversations
4. **English Only**: No multilingual support
5. **Static Learning**: Cannot learn from user interactions

### Future Enhancements

1. **Expand Dataset**: Add 100+ FAQs covering more topics
2. **Conversational AI**: Implement context-aware dialogue
3. **User Feedback Loop**: Allow users to rate answers
4. **Multilingual Support**: Add Spanish, Hindi, Chinese
5. **Deep Learning**: Upgrade to transformer models (BERT, GPT)
6. **Voice Interface**: Add speech-to-text capabilities
7. **Mobile App**: Create iOS/Android versions
8. **Analytics Dashboard**: Track most asked questions
9. **Personalization**: Customize based on user's year/major
10. **Integration**: Connect with university systems

---

## Social Impact

This project promotes **educational equity** by:

- Democratizing access to hidden curriculum knowledge
- Supporting first-generation college students
- Reducing information asymmetry
- Building student confidence
- Improving academic and career outcomes

See [SOCIAL_IMPACT.md](SOCIAL_IMPACT.md) for detailed analysis.

---

## Academic Context

This project fulfills requirements for an **Artificial Intelligence internship** by demonstrating:

- Practical application of NLP techniques
- Machine learning concepts (feature extraction, similarity metrics)
- Software engineering best practices
- Real-world problem solving
- Social responsibility in AI

---

## Credits & References

### Libraries

- **NLTK**: [https://www.nltk.org/](https://www.nltk.org/)
- **Scikit-learn**: [https://scikit-learn.org/](https://scikit-learn.org/)
- **Streamlit**: [https://streamlit.io/](https://streamlit.io/)

### Research

- Hidden Curriculum concept: Academic literature on educational equity
- FAQ answers: Compiled from university career centers and academic advising resources

---

## License

This project is created for educational purposes as part of an AI internship.

---

## Contact

For questions or feedback about this project, please contact:

**[Your Name]**  
**[Your University]**  
**[Your Email]**

---

## Acknowledgments

Thank you to:
- University career services for hidden curriculum insights
- First-generation student organizations for feedback
- AI/NLP open-source community
- Internship supervisor and mentors

---

**Project Status**: ✅ Complete and Submission-Ready

**Last Updated**: December 2025
