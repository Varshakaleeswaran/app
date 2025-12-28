import pandas as pd
import json
from datetime import datetime
from pathlib import Path

class FeedbackManager:
    """
    Manages user feedback collection and analysis for the chatbot.
    
    Collects ratings, comments, and analytics to improve chatbot performance.
    
    Attributes:
        storage_path (str): Path to feedback storage file
        feedback_data (DataFrame): Loaded feedback data
    """
    
    def __init__(self, storage_path='data/feedback_data.csv'):
        """
        Initialize feedback manager.
        
        Args:
            storage_path (str): Path to CSV file for storing feedback
        """
        self.storage_path = storage_path
        
        # Create data directory if it doesn't exist
        Path(storage_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Load existing feedback or create new DataFrame
        try:
            self.feedback_data = pd.read_csv(storage_path)
        except FileNotFoundError:
            self.feedback_data = pd.DataFrame(columns=[
                'timestamp', 'question', 'answer_id', 'rating', 
                'comment', 'confidence_score', 'session_id'
            ])
            self.feedback_data.to_csv(storage_path, index=False)
    
    def record_feedback(self, question, answer_id, rating, comment=None, 
                       confidence_score=None, session_id=None):
        """
        Store user feedback for a chatbot response.
        
        Args:
            question (str): User's question
            answer_id (int): Index of matched FAQ
            rating (int): User rating (1-5 or thumbs up/down as 1/0)
            comment (str): Optional user comment
            confidence_score (float): Confidence score of the response
            session_id (str): Session identifier
            
        Returns:
            bool: True if feedback recorded successfully
        """
        feedback_entry = {
            'timestamp': datetime.now().isoformat(),
            'question': question,
            'answer_id': answer_id,
            'rating': rating,
            'comment': comment if comment else '',
            'confidence_score': confidence_score if confidence_score else 0.0,
            'session_id': session_id if session_id else ''
        }
        
        # Append to DataFrame
        self.feedback_data = pd.concat([
            self.feedback_data, 
            pd.DataFrame([feedback_entry])
        ], ignore_index=True)
        
        # Save to CSV
        self.feedback_data.to_csv(self.storage_path, index=False)
        
        return True
    
    def get_statistics(self):
        """
        Calculate feedback statistics.
        
        Returns:
            dict: Statistics including satisfaction rate, total feedback, etc.
        """
        if len(self.feedback_data) == 0:
            return {
                'total_feedback': 0,
                'satisfaction_rate': 0.0,
                'average_rating': 0.0,
                'positive_feedback': 0,
                'negative_feedback': 0
            }
        
        total = len(self.feedback_data)
        
        # For binary ratings (thumbs up/down)
        positive = len(self.feedback_data[self.feedback_data['rating'] == 1])
        negative = len(self.feedback_data[self.feedback_data['rating'] == 0])
        
        # Calculate satisfaction rate
        satisfaction_rate = (positive / total * 100) if total > 0 else 0.0
        
        # Average rating
        avg_rating = self.feedback_data['rating'].mean()
        
        return {
            'total_feedback': total,
            'satisfaction_rate': satisfaction_rate,
            'average_rating': avg_rating,
            'positive_feedback': positive,
            'negative_feedback': negative
        }
    
    def get_low_rated_questions(self, threshold=0):
        """
        Identify FAQs with low ratings that need improvement.
        
        Args:
            threshold (int): Maximum rating to consider as low (0 for thumbs down)
            
        Returns:
            DataFrame: Low-rated questions with details
        """
        low_rated = self.feedback_data[self.feedback_data['rating'] <= threshold]
        
        if len(low_rated) == 0:
            return pd.DataFrame()
        
        # Group by answer_id and count
        problem_faqs = low_rated.groupby('answer_id').agg({
            'question': 'count',
            'comment': lambda x: list(x.dropna())
        }).rename(columns={'question': 'negative_count'})
        
        return problem_faqs.sort_values('negative_count', ascending=False)
    
    def get_recent_feedback(self, n=10):
        """
        Get the most recent feedback entries.
        
        Args:
            n (int): Number of recent entries to return
            
        Returns:
            DataFrame: Recent feedback entries
        """
        return self.feedback_data.tail(n)
    
    def export_report(self, output_path='data/feedback_report.json'):
        """
        Generate and export a comprehensive feedback report.
        
        Args:
            output_path (str): Path to save the report
            
        Returns:
            dict: Complete feedback report
        """
        stats = self.get_statistics()
        low_rated = self.get_low_rated_questions()
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'statistics': stats,
            'low_rated_faqs': low_rated.to_dict() if not low_rated.empty else {},
            'total_entries': len(self.feedback_data),
            'recent_comments': self.feedback_data[
                self.feedback_data['comment'] != ''
            ]['comment'].tail(10).tolist()
        }
        
        # Save to JSON
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        return report
    
    def get_feedback_by_session(self, session_id):
        """
        Get all feedback for a specific session.
        
        Args:
            session_id (str): Session identifier
            
        Returns:
            DataFrame: Feedback from the specified session
        """
        return self.feedback_data[self.feedback_data['session_id'] == session_id]
    
    def clear_all_feedback(self):
        """
        Clear all feedback data (use with caution).
        
        Returns:
            bool: True if cleared successfully
        """
        self.feedback_data = pd.DataFrame(columns=[
            'timestamp', 'question', 'answer_id', 'rating', 
            'comment', 'confidence_score', 'session_id'
        ])
        self.feedback_data.to_csv(self.storage_path, index=False)
        return True
