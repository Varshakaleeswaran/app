import pandas as pd
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import string
import os
from datetime import datetime
from collections import Counter

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet', quiet=True)

# punkt_tab is downloaded as part of punkt in newer versions

class ConversationContext:
    """
    Manages conversation context for multi-turn dialogue.
    
    Tracks conversation history to enable context-aware responses and follow-up questions.
    
    Attributes:
        history (list): List of conversation exchanges
        max_history (int): Maximum number of exchanges to remember
    """
    
    def __init__(self, max_history=5):
        """
        Initialize conversation context.
        
        Args:
            max_history (int): Maximum conversation exchanges to track
        """
        self.history = []
        self.max_history = max_history
        self.context_keywords = []
    
    def add_exchange(self, question, answer, confidence, matched_faq_id=None):
        """
        Store a Q&A exchange in conversation history.
        
        Args:
            question (str): User's question
            answer (str): Chatbot's answer
            confidence (float): Confidence score
            matched_faq_id (int): Index of matched FAQ
        """
        exchange = {
            'timestamp': datetime.now(),
            'question': question,
            'answer': answer,
            'confidence': confidence,
            'matched_faq_id': matched_faq_id
        }
        
        self.history.append(exchange)
        
        # Keep only recent history
        if len(self.history) > self.max_history:
            self.history.pop(0)
        
        # Update context keywords
        self._update_context_keywords()
    
    def _update_context_keywords(self):
        """
        Extract and update keywords from conversation history.
        """
        all_words = []
        for exchange in self.history:
            # Simple tokenization for context
            words = exchange['question'].lower().split()
            all_words.extend(words)
        
        # Get most common words as context
        word_counts = Counter(all_words)
        self.context_keywords = [word for word, count in word_counts.most_common(10)]
    
    def get_context_keywords(self):
        """
        Get current context keywords.
        
        Returns:
            list: Most relevant keywords from conversation
        """
        return self.context_keywords
    
    def get_history(self):
        """
        Get conversation history.
        
        Returns:
            list: List of conversation exchanges
        """
        return self.history
    
    def clear(self):
        """
        Reset conversation context.
        """
        self.history = []
        self.context_keywords = []

class HiddenCurriculumChatbot:
    """
    An NLP-based FAQ chatbot that helps college freshers understand the hidden curriculum.
    
    This chatbot uses TF-IDF vectorization and cosine similarity to match user queries
    with the most relevant FAQ from a pre-built dataset.
    
    Attributes:
        df (DataFrame): The FAQ dataset containing questions and answers
        lemmatizer (WordNetLemmatizer): NLTK lemmatizer for word normalization
        stop_words (set): Set of English stopwords to remove during preprocessing
        vectorizer (TfidfVectorizer): Scikit-learn TF-IDF vectorizer
        tfidf_matrix (array): TF-IDF matrix of FAQ questions
        confidence_threshold (float): Minimum similarity score to return an answer
    """
    
    def __init__(self, data_path='data/hidden_curriculum_faqs.csv', confidence_threshold=0.2):
        """
        Initialize the chatbot with FAQ data and NLP components.
        
        Args:
            data_path (str): Path to the CSV file containing FAQ data
            confidence_threshold (float): Minimum cosine similarity score (0-1)
        """
        # Load FAQ dataset
        self.df = pd.read_csv(data_path)
        
        # Initialize NLP components
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        
        # Set confidence threshold
        self.confidence_threshold = confidence_threshold
        
        # Initialize and fit TF-IDF vectorizer on FAQ questions
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            max_features=500,
            ngram_range=(1, 2)  # Use unigrams and bigrams
        )
        
        # Preprocess all FAQ questions
        preprocessed_questions = [self.preprocess_text(q) for q in self.df['question']]
        
        # Create TF-IDF matrix from FAQ questions
        self.tfidf_matrix = self.vectorizer.fit_transform(preprocessed_questions)
    
    def preprocess_text(self, text):
        """
        Preprocess text using NLP techniques.
        
        Steps:
        1. Convert to lowercase
        2. Tokenize into words
        3. Remove punctuation
        4. Remove stopwords
        5. Lemmatize words
        
        Args:
            text (str): Input text to preprocess
            
        Returns:
            str: Preprocessed text
        """
        # Convert to lowercase
        text = text.lower()
        
        # Tokenization: Split text into words
        tokens = word_tokenize(text)
        
        # Remove punctuation and stopwords, then lemmatize
        processed_tokens = [
            self.lemmatizer.lemmatize(token) 
            for token in tokens 
            if token not in string.punctuation and token not in self.stop_words
        ]
        
        # Join tokens back into a string
        return ' '.join(processed_tokens)
    
    def get_response(self, user_query, context=None):
        """
        Get chatbot response for a user query using TF-IDF and cosine similarity.
        
        Process:
        1. Preprocess user query
        2. Optionally enhance with conversation context
        3. Convert query to TF-IDF vector
        4. Calculate cosine similarity with all FAQ questions
        5. Return answer with highest similarity score and matched FAQ ID
        
        Args:
            user_query (str): User's question
            context (ConversationContext): Optional conversation context
            
        Returns:
            tuple: (answer, confidence_score, matched_faq_id, follow_up_suggestions)
        """
        # Preprocess the user query
        preprocessed_query = self.preprocess_text(user_query)
        
        # Enhance query with context keywords if available
        if context and context.get_context_keywords():
            context_keywords = ' '.join(context.get_context_keywords()[:3])
            enhanced_query = f"{preprocessed_query} {context_keywords}"
        else:
            enhanced_query = preprocessed_query
        
        # Convert query to TF-IDF vector
        query_vector = self.vectorizer.transform([enhanced_query])
        
        # Calculate cosine similarity between query and all FAQ questions
        similarity_scores = cosine_similarity(query_vector, self.tfidf_matrix)
        
        # Get the index of the most similar question
        best_match_idx = np.argmax(similarity_scores)
        best_score = similarity_scores[0][best_match_idx]
        
        # Get follow-up suggestions (top 3 related FAQs)
        follow_up_suggestions = self._get_follow_up_suggestions(similarity_scores[0], best_match_idx)
        
        # Check if similarity score meets threshold
        if best_score < self.confidence_threshold:
            return (
                "I'm not sure about that specific question. Could you rephrase it or ask about topics like: "
                "emailing professors, office hours, class participation, time management, internships, networking, "
                "academic integrity, student resources, financial aid, or campus life?",
                best_score,
                None,
                follow_up_suggestions
            )
        
        # Return the corresponding answer, confidence score, FAQ ID, and suggestions
        answer = self.df.iloc[best_match_idx]['answer']
        return answer, best_score, best_match_idx, follow_up_suggestions
    
    def _get_follow_up_suggestions(self, similarity_scores, best_match_idx, top_n=3):
        """
        Get follow-up question suggestions based on similarity scores.
        
        Args:
            similarity_scores (array): Similarity scores for all FAQs
            best_match_idx (int): Index of best match
            top_n (int): Number of suggestions to return
            
        Returns:
            list: List of suggested follow-up questions
        """
        # Get indices of top similar questions (excluding the best match)
        top_indices = np.argsort(similarity_scores)[::-1]
        suggestions = []
        
        for idx in top_indices:
            if idx != best_match_idx and len(suggestions) < top_n:
                if similarity_scores[idx] > 0.1:  # Minimum relevance threshold
                    suggestions.append(self.df.iloc[idx]['question'])
        
        return suggestions
    
    def get_all_topics(self):
        """
        Get a list of all available FAQ topics for user reference.
        
        Returns:
            list: All FAQ questions in the dataset
        """
        return self.df['question'].tolist()
    
    def get_categories(self):
        """
        Get all unique categories from the FAQ dataset.
        
        Returns:
            list: List of unique categories
        """
        if 'category' in self.df.columns:
            return sorted(self.df['category'].unique().tolist())
        return []
    
    def get_faqs_by_category(self, category):
        """
        Get all FAQs belonging to a specific category.
        
        Args:
            category (str): Category name
            
        Returns:
            DataFrame: FAQs in the specified category
        """
        if 'category' in self.df.columns:
            return self.df[self.df['category'] == category]
        return pd.DataFrame()
    
    def get_faq_count(self):
        """
        Get total number of FAQs in the database.
        
        Returns:
            int: Number of FAQs
        """
        return len(self.df)
