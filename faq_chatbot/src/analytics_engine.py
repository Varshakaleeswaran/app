import pandas as pd
import json
from datetime import datetime, timedelta
from pathlib import Path
from collections import Counter

class AnalyticsEngine:
    """
    Tracks and analyzes chatbot usage patterns and performance.
    
    Provides insights for administrators to improve chatbot effectiveness.
    
    Attributes:
        log_path (str): Path to query log file
        query_logs (DataFrame): Loaded query log data
    """
    
    def __init__(self, log_path='data/query_logs.csv'):
        """
        Initialize analytics engine.
        
        Args:
            log_path (str): Path to CSV file for storing query logs
        """
        self.log_path = log_path
        
        # Create data directory if it doesn't exist
        Path(log_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Load existing logs or create new DataFrame
        try:
            self.query_logs = pd.read_csv(log_path)
            self.query_logs['timestamp'] = pd.to_datetime(self.query_logs['timestamp'])
        except FileNotFoundError:
            self.query_logs = pd.DataFrame(columns=[
                'timestamp', 'question', 'matched_faq_id', 'confidence',
                'category', 'session_id', 'response_time_ms'
            ])
            self.query_logs.to_csv(log_path, index=False)
    
    def log_query(self, question, matched_faq_id, confidence, category=None,
                  session_id=None, response_time_ms=None):
        """
        Record a chatbot query for analytics.
        
        Args:
            question (str): User's question
            matched_faq_id (int): Index of matched FAQ (None if no match)
            confidence (float): Confidence score
            category (str): FAQ category
            session_id (str): Session identifier
            response_time_ms (float): Response time in milliseconds
            
        Returns:
            bool: True if logged successfully
        """
        log_entry = {
            'timestamp': datetime.now(),
            'question': question,
            'matched_faq_id': matched_faq_id if matched_faq_id is not None else -1,
            'confidence': confidence,
            'category': category if category else 'Unknown',
            'session_id': session_id if session_id else '',
            'response_time_ms': response_time_ms if response_time_ms else 0
        }
        
        # Append to DataFrame
        self.query_logs = pd.concat([
            self.query_logs,
            pd.DataFrame([log_entry])
        ], ignore_index=True)
        
        # Save to CSV
        self.query_logs.to_csv(self.log_path, index=False)
        
        return True
    
    def get_top_questions(self, n=10):
        """
        Get the most frequently asked questions.
        
        Args:
            n (int): Number of top questions to return
            
        Returns:
            DataFrame: Top questions with counts
        """
        if len(self.query_logs) == 0:
            return pd.DataFrame()
        
        question_counts = self.query_logs['question'].value_counts().head(n)
        return pd.DataFrame({
            'question': question_counts.index,
            'count': question_counts.values
        })
    
    def get_confidence_distribution(self):
        """
        Get distribution of confidence scores.
        
        Returns:
            dict: Confidence score statistics
        """
        if len(self.query_logs) == 0:
            return {
                'mean': 0.0,
                'median': 0.0,
                'min': 0.0,
                'max': 0.0,
                'std': 0.0
            }
        
        return {
            'mean': self.query_logs['confidence'].mean(),
            'median': self.query_logs['confidence'].median(),
            'min': self.query_logs['confidence'].min(),
            'max': self.query_logs['confidence'].max(),
            'std': self.query_logs['confidence'].std()
        }
    
    def get_usage_over_time(self, days=30):
        """
        Get query counts over time.
        
        Args:
            days (int): Number of days to analyze
            
        Returns:
            DataFrame: Daily query counts
        """
        if len(self.query_logs) == 0:
            return pd.DataFrame()
        
        # Filter to recent days
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_logs = self.query_logs[self.query_logs['timestamp'] >= cutoff_date]
        
        # Group by date
        recent_logs['date'] = recent_logs['timestamp'].dt.date
        daily_counts = recent_logs.groupby('date').size().reset_index(name='count')
        
        return daily_counts
    
    def get_category_popularity(self):
        """
        Get usage statistics by category.
        
        Returns:
            DataFrame: Category usage counts
        """
        if len(self.query_logs) == 0:
            return pd.DataFrame()
        
        category_counts = self.query_logs['category'].value_counts()
        return pd.DataFrame({
            'category': category_counts.index,
            'count': category_counts.values,
            'percentage': (category_counts.values / len(self.query_logs) * 100)
        })
    
    def get_low_confidence_queries(self, threshold=0.3):
        """
        Get questions with low confidence scores that may need attention.
        
        Args:
            threshold (float): Maximum confidence score to consider as low
            
        Returns:
            DataFrame: Low confidence queries
        """
        if len(self.query_logs) == 0:
            return pd.DataFrame()
        
        low_conf = self.query_logs[self.query_logs['confidence'] < threshold]
        
        # Group similar questions
        question_counts = low_conf['question'].value_counts().reset_index()
        question_counts.columns = ['question', 'occurrence_count']
        
        return question_counts.head(20)
    
    def get_performance_metrics(self):
        """
        Get overall performance metrics.
        
        Returns:
            dict: Performance statistics
        """
        if len(self.query_logs) == 0:
            return {
                'total_queries': 0,
                'avg_confidence': 0.0,
                'avg_response_time_ms': 0.0,
                'successful_matches': 0,
                'failed_matches': 0,
                'success_rate': 0.0
            }
        
        total = len(self.query_logs)
        successful = len(self.query_logs[self.query_logs['matched_faq_id'] >= 0])
        failed = total - successful
        
        return {
            'total_queries': total,
            'avg_confidence': self.query_logs['confidence'].mean(),
            'avg_response_time_ms': self.query_logs['response_time_ms'].mean(),
            'successful_matches': successful,
            'failed_matches': failed,
            'success_rate': (successful / total * 100) if total > 0 else 0.0
        }
    
    def generate_insights(self):
        """
        Generate AI-powered insights and recommendations.
        
        Returns:
            list: List of insight strings
        """
        insights = []
        
        if len(self.query_logs) == 0:
            return ["No data available yet. Start using the chatbot to generate insights!"]
        
        # Insight 1: Overall performance
        metrics = self.get_performance_metrics()
        if metrics['success_rate'] >= 80:
            insights.append(f"✅ Excellent performance! {metrics['success_rate']:.1f}% of queries successfully matched.")
        elif metrics['success_rate'] >= 60:
            insights.append(f"⚠️ Good performance at {metrics['success_rate']:.1f}%, but there's room for improvement.")
        else:
            insights.append(f"❌ Low success rate ({metrics['success_rate']:.1f}%). Consider expanding the FAQ database.")
        
        # Insight 2: Low confidence queries
        low_conf = self.get_low_confidence_queries()
        if len(low_conf) > 0:
            insights.append(f"📊 {len(low_conf)} unique questions have low confidence scores. Review these to add new FAQs.")
        
        # Insight 3: Popular categories
        categories = self.get_category_popularity()
        if len(categories) > 0:
            top_category = categories.iloc[0]['category']
            top_percentage = categories.iloc[0]['percentage']
            insights.append(f"🔥 Most popular category: '{top_category}' ({top_percentage:.1f}% of queries)")
        
        # Insight 4: Response time
        if metrics['avg_response_time_ms'] > 0:
            if metrics['avg_response_time_ms'] < 500:
                insights.append(f"⚡ Fast response time: {metrics['avg_response_time_ms']:.0f}ms average")
            else:
                insights.append(f"🐌 Response time could be improved: {metrics['avg_response_time_ms']:.0f}ms average")
        
        # Insight 5: Usage trends
        usage = self.get_usage_over_time(days=7)
        if len(usage) >= 2:
            recent_avg = usage.tail(3)['count'].mean()
            older_avg = usage.head(3)['count'].mean()
            if recent_avg > older_avg * 1.2:
                insights.append("📈 Usage is trending upward! More students are discovering the chatbot.")
            elif recent_avg < older_avg * 0.8:
                insights.append("📉 Usage is declining. Consider promoting the chatbot more actively.")
        
        return insights
    
    def export_analytics_report(self, output_path='data/analytics_report.json'):
        """
        Generate and export a comprehensive analytics report.
        
        Args:
            output_path (str): Path to save the report
            
        Returns:
            dict: Complete analytics report
        """
        report = {
            'generated_at': datetime.now().isoformat(),
            'performance_metrics': self.get_performance_metrics(),
            'confidence_distribution': self.get_confidence_distribution(),
            'top_questions': self.get_top_questions().to_dict('records'),
            'category_popularity': self.get_category_popularity().to_dict('records'),
            'low_confidence_queries': self.get_low_confidence_queries().to_dict('records'),
            'insights': self.generate_insights(),
            'total_logs': len(self.query_logs)
        }
        
        # Save to JSON
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        return report
    
    def clear_old_logs(self, days=90):
        """
        Remove logs older than specified days.
        
        Args:
            days (int): Keep logs from last N days
            
        Returns:
            int: Number of logs removed
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        old_count = len(self.query_logs)
        
        self.query_logs = self.query_logs[self.query_logs['timestamp'] >= cutoff_date]
        self.query_logs.to_csv(self.log_path, index=False)
        
        return old_count - len(self.query_logs)
