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

try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab', quiet=True)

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
    
    def get_response(self, user_query):
        """
        Get chatbot response for a user query using TF-IDF and cosine similarity.
        
        Process:
        1. Preprocess user query
        2. Convert query to TF-IDF vector
        3. Calculate cosine similarity with all FAQ questions
        4. Return answer with highest similarity score
        
        Args:
            user_query (str): User's question
            
        Returns:
            tuple: (answer, confidence_score)
        """
        # Preprocess the user query
        preprocessed_query = self.preprocess_text(user_query)
        
        # Convert query to TF-IDF vector
        query_vector = self.vectorizer.transform([preprocessed_query])
        
        # Calculate cosine similarity between query and all FAQ questions
        similarity_scores = cosine_similarity(query_vector, self.tfidf_matrix)
        
        # Get the index of the most similar question
        best_match_idx = np.argmax(similarity_scores)
        best_score = similarity_scores[0][best_match_idx]
        
        # Check if similarity score meets threshold
        if best_score < self.confidence_threshold:
            return (
                "I'm not sure about that specific question. Could you rephrase it or ask about topics like: "
                "emailing professors, office hours, class participation, time management, internships, networking, "
                "academic integrity, or student resources?",
                best_score
            )
        
        # Return the corresponding answer and confidence score
        answer = self.df.iloc[best_match_idx]['answer']
        return answer, best_score
    
    def get_all_topics(self):
        """
        Get a list of all available FAQ topics for user reference.
        
        Returns:
            list: All FAQ questions in the dataset
        """
        return self.df['question'].tolist()
