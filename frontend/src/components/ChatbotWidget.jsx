import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { 
  MessageCircle, 
  Send, 
  ThumbsUp, 
  ThumbsDown, 
  Trash2, 
  BarChart3,
  BookOpen,
  Sparkles
} from 'lucide-react';

const ChatbotWidget = () => {
  // State management
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId] = useState(() => `session-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`);
  const [categories, setCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [faqs, setFaqs] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [activeTab, setActiveTab] = useState('chat');
  
  const scrollRef = useRef(null);
  const API_BASE_URL = process.env.REACT_APP_CHATBOT_API_URL || 'http://localhost:8000';

  // Scroll to bottom when messages change
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  // Load categories on mount
  useEffect(() => {
    loadCategories();
    loadAnalytics();
  }, []);

  // Load FAQs when category changes
  useEffect(() => {
    if (selectedCategory && selectedCategory !== 'all') {
      loadFAQsByCategory(selectedCategory);
    } else {
      loadAllFAQs();
    }
  }, [selectedCategory]);

  const loadCategories = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/chat/categories`);
      setCategories(response.data.categories);
    } catch (error) {
      console.error('Error loading categories:', error);
    }
  };

  const loadFAQsByCategory = async (category) => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/chat/faqs/${category}`);
      setFaqs(response.data.faqs);
    } catch (error) {
      console.error('Error loading FAQs:', error);
    }
  };

  const loadAllFAQs = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/chat/faqs`);
      setFaqs(response.data.faqs);
    } catch (error) {
      console.error('Error loading FAQs:', error);
    }
  };

  const loadAnalytics = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/chat/analytics`);
      setAnalytics(response.data);
    } catch (error) {
      console.error('Error loading analytics:', error);
    }
  };

  const sendMessage = async () => {
    if (!inputValue.trim()) return;

    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: inputValue,
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      const response = await axios.post(`${API_BASE_URL}/api/chat/query`, {
        question: inputValue,
        session_id: sessionId,
        use_context: true
      });

      const botMessage = {
        id: Date.now() + 1,
        type: 'bot',
        content: response.data.answer,
        confidence: response.data.confidence,
        faqId: response.data.matched_faq_id,
        suggestions: response.data.follow_up_suggestions,
        timestamp: response.data.timestamp
      };

      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage = {
        id: Date.now() + 1,
        type: 'bot',
        content: 'Sorry, I encountered an error. Please try again.',
        confidence: 0,
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const submitFeedback = async (messageId, rating) => {
    const message = messages.find(m => m.id === messageId);
    if (!message) return;

    try {
      await axios.post(`${API_BASE_URL}/api/chat/feedback`, {
        question: messages.find(m => m.id === messageId - 1)?.content || '',
        answer_id: message.faqId,
        rating: rating,
        confidence_score: message.confidence,
        session_id: sessionId
      });

      // Update message to show feedback was submitted
      setMessages(prev => prev.map(m => 
        m.id === messageId ? { ...m, feedbackSubmitted: rating } : m
      ));
    } catch (error) {
      console.error('Error submitting feedback:', error);
    }
  };

  const clearChat = async () => {
    setMessages([]);
    try {
      await axios.delete(`${API_BASE_URL}/api/chat/context/${sessionId}`);
    } catch (error) {
      console.error('Error clearing context:', error);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="w-full max-w-6xl mx-auto p-4">
      <Card className="shadow-lg">
        <CardHeader className="bg-gradient-to-r from-purple-600 to-indigo-600 text-white">
          <CardTitle className="flex items-center gap-2 text-2xl">
            <MessageCircle className="w-6 h-6" />
            Hidden Curriculum FAQ Chatbot
          </CardTitle>
          <CardDescription className="text-purple-100">
            AI-powered guidance for college success • 50+ FAQs • Multi-turn dialogue
          </CardDescription>
        </CardHeader>

        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="chat" className="flex items-center gap-2">
              <MessageCircle className="w-4 h-4" />
              Chat
            </TabsTrigger>
            <TabsTrigger value="browse" className="flex items-center gap-2">
              <BookOpen className="w-4 h-4" />
              Browse FAQs
            </TabsTrigger>
            <TabsTrigger value="analytics" className="flex items-center gap-2">
              <BarChart3 className="w-4 h-4" />
              Analytics
            </TabsTrigger>
          </TabsList>

          {/* Chat Tab */}
          <TabsContent value="chat" className="space-y-4">
            <CardContent className="p-6">
              <ScrollArea className="h-[500px] pr-4" ref={scrollRef}>
                {messages.length === 0 ? (
                  <Alert className="bg-gradient-to-r from-purple-50 to-indigo-50 border-purple-200">
                    <Sparkles className="w-4 h-4" />
                    <AlertDescription>
                      <div className="space-y-2">
                        <p className="font-semibold">Welcome! I'm here to help you navigate college life.</p>
                        <p className="text-sm">Ask me about:</p>
                        <ul className="text-sm list-disc list-inside space-y-1">
                          <li>Professional communication & emailing professors</li>
                          <li>Academic expectations & study strategies</li>
                          <li>Career preparation & internships</li>
                          <li>Financial aid & scholarships</li>
                          <li>Campus life & wellness resources</li>
                        </ul>
                      </div>
                    </AlertDescription>
                  </Alert>
                ) : (
                  <div className="space-y-4">
                    {messages.map((message) => (
                      <div key={message.id}>
                        {message.type === 'user' ? (
                          <div className="flex justify-end">
                            <div className="bg-gradient-to-r from-purple-600 to-indigo-600 text-white rounded-2xl rounded-tr-sm px-4 py-3 max-w-[80%]">
                              <p className="text-sm">{message.content}</p>
                            </div>
                          </div>
                        ) : (
                          <div className="flex justify-start">
                            <div className="space-y-2 max-w-[80%]">
                              <div className="bg-gray-100 rounded-2xl rounded-tl-sm px-4 py-3 border-l-4 border-purple-500">
                                <p className="text-sm text-gray-800">{message.content}</p>
                                {message.confidence !== undefined && (
                                  <Badge variant="secondary" className="mt-2">
                                    Confidence: {(message.confidence * 100).toFixed(1)}%
                                  </Badge>
                                )}
                              </div>
                              
                              {message.suggestions && message.suggestions.length > 0 && (
                                <div className="bg-green-50 rounded-lg p-3 border border-green-200">
                                  <p className="text-xs font-semibold text-green-800 mb-2">💡 Related questions:</p>
                                  <ul className="text-xs text-green-700 space-y-1">
                                    {message.suggestions.slice(0, 3).map((suggestion, idx) => (
                                      <li key={idx} className="truncate">• {suggestion}</li>
                                    ))}
                                  </ul>
                                </div>
                              )}
                              
                              {!message.feedbackSubmitted && (
                                <div className="flex gap-2">
                                  <Button
                                    size="sm"
                                    variant="outline"
                                    onClick={() => submitFeedback(message.id, 1)}
                                    className="flex items-center gap-1"
                                  >
                                    <ThumbsUp className="w-3 h-3" />
                                    Helpful
                                  </Button>
                                  <Button
                                    size="sm"
                                    variant="outline"
                                    onClick={() => submitFeedback(message.id, 0)}
                                    className="flex items-center gap-1"
                                  >
                                    <ThumbsDown className="w-3 h-3" />
                                    Not Helpful
                                  </Button>
                                </div>
                              )}
                              
                              {message.feedbackSubmitted !== undefined && (
                                <p className="text-xs text-green-600">
                                  ✓ Feedback submitted
                                </p>
                              )}
                            </div>
                          </div>
                        )}
                      </div>
                    ))}
                    
                    {isLoading && (
                      <div className="flex justify-start">
                        <div className="bg-gray-100 rounded-2xl px-4 py-3">
                          <p className="text-sm text-gray-600">Thinking...</p>
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </ScrollArea>
            </CardContent>

            <CardFooter className="flex-col gap-2">
              <div className="flex w-full gap-2">
                <Input
                  placeholder="Ask your question here..."
                  value={inputValue}
                  onChange={(e) => setInputValue(e.target.value)}
                  onKeyPress={handleKeyPress}
                  disabled={isLoading}
                  className="flex-1"
                />
                <Button onClick={sendMessage} disabled={isLoading || !inputValue.trim()}>
                  <Send className="w-4 h-4" />
                </Button>
                <Button variant="outline" onClick={clearChat}>
                  <Trash2 className="w-4 h-4" />
                </Button>
              </div>
              <p className="text-xs text-gray-500">
                Session ID: {sessionId.slice(0, 20)}... • {messages.length} messages
              </p>
            </CardFooter>
          </TabsContent>

          {/* Browse FAQs Tab */}
          <TabsContent value="browse" className="space-y-4">
            <CardContent className="p-6">
              <div className="mb-4">
                <Select value={selectedCategory} onValueChange={setSelectedCategory}>
                  <SelectTrigger>
                    <SelectValue placeholder="Select a category" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All Categories</SelectItem>
                    {categories.map(cat => (
                      <SelectItem key={cat} value={cat}>{cat}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <ScrollArea className="h-[500px]">
                <div className="space-y-4">
                  {faqs.map((faq, idx) => (
                    <Card key={idx} className="border-l-4 border-purple-500">
                      <CardHeader>
                        <CardTitle className="text-sm font-semibold text-purple-700">
                          {faq.question}
                        </CardTitle>
                        <Badge variant="secondary" className="w-fit">
                          {faq.category}
                        </Badge>
                      </CardHeader>
                      <CardContent>
                        <p className="text-sm text-gray-700">{faq.answer}</p>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </ScrollArea>
            </CardContent>
          </TabsContent>

          {/* Analytics Tab */}
          <TabsContent value="analytics" className="space-y-4">
            <CardContent className="p-6">
              {analytics ? (
                <div className="space-y-6">
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <Card>
                      <CardHeader className="pb-2">
                        <CardDescription>Total Queries</CardDescription>
                      </CardHeader>
                      <CardContent>
                        <p className="text-2xl font-bold">{analytics.total_queries}</p>
                      </CardContent>
                    </Card>
                    
                    <Card>
                      <CardHeader className="pb-2">
                        <CardDescription>Avg Confidence</CardDescription>
                      </CardHeader>
                      <CardContent>
                        <p className="text-2xl font-bold">{analytics.avg_confidence.toFixed(2)}</p>
                      </CardContent>
                    </Card>
                    
                    <Card>
                      <CardHeader className="pb-2">
                        <CardDescription>Success Rate</CardDescription>
                      </CardHeader>
                      <CardContent>
                        <p className="text-2xl font-bold">{analytics.success_rate.toFixed(1)}%</p>
                      </CardContent>
                    </Card>
                    
                    <Card>
                      <CardHeader className="pb-2">
                        <CardDescription>Satisfaction</CardDescription>
                      </CardHeader>
                      <CardContent>
                        <p className="text-2xl font-bold">{analytics.satisfaction_rate.toFixed(1)}%</p>
                      </CardContent>
                    </Card>
                  </div>

                  <Separator />

                  <div>
                    <h3 className="text-lg font-semibold mb-3">💡 AI-Generated Insights</h3>
                    <div className="space-y-2">
                      {analytics.insights.map((insight, idx) => (
                        <Alert key={idx}>
                          <AlertDescription>{insight}</AlertDescription>
                        </Alert>
                      ))}
                    </div>
                  </div>

                  <Button onClick={loadAnalytics} variant="outline" className="w-full">
                    Refresh Analytics
                  </Button>
                </div>
              ) : (
                <p className="text-center text-gray-500">Loading analytics...</p>
              )}
            </CardContent>
          </TabsContent>
        </Tabs>
      </Card>
    </div>
  );
};

export default ChatbotWidget;
