import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from collections import Counter
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from wordcloud import WordCloud
import os

class SentimentDashboard(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Apple Vision Pro Feedback Dashboard")
        self.geometry("800x600")

        # Load and process data
        try:
            self.df = pd.read_csv("analyzed_feedback.csv")
        except FileNotFoundError:
            messagebox.showerror("Error", "The 'analyzed_feedback.csv' file was not found.\nPlease run the analysis script first and ensure the file is in the same folder.")
            self.destroy()
            return
            
        self.process_data()
        self.create_widgets()

    def process_data(self):
        """Analyzes the dataframe to extract key metrics."""
        # Sentiment counts
        self.sentiment_counts = self.df['sentiment'].value_counts()

        # Process aspects
        positive_aspects = []
        negative_aspects = []
        all_aspects_text = ''

        for index, row in self.df.iterrows():
            if pd.notna(row['aspects']) and row['aspects'].lower() not in ['none', 'error']:
                aspects_list = [aspect.strip().lower() for aspect in row['aspects'].split(',')]
                all_aspects_text += ' '.join(aspects_list) + ' '
                
                if row['sentiment'] == 'Positive':
                    positive_aspects.extend(aspects_list)
                elif row['sentiment'] == 'Negative':
                    negative_aspects.extend(aspects_list)
        
        # Get top 5 of each
        self.top_positive = Counter(positive_aspects).most_common(5)
        self.top_negative = Counter(negative_aspects).most_common(5)
        self.wordcloud_text = all_aspects_text

    def create_widgets(self):
        """Creates the tabbed interface and populates it."""
        notebook = ttk.Notebook(self)
        notebook.pack(pady=10, padx=10, expand=True, fill="both")

        # Create tabs
        summary_tab = ttk.Frame(notebook)
        viz_tab = ttk.Frame(notebook)
        recommendations_tab = ttk.Frame(notebook)

        notebook.add(summary_tab, text="📊 Summary Dashboard")
        notebook.add(viz_tab, text="📈 Visualizations")
        notebook.add(recommendations_tab, text="💡 Recommendations")

        # Populate each tab
        self.populate_summary_tab(summary_tab)
        self.populate_viz_tab(viz_tab)
        self.populate_recommendations_tab(recommendations_tab)

    def populate_summary_tab(self, tab):
        """Fills the summary tab with key findings."""
        # Sentiment Distribution
        sentiment_frame = ttk.LabelFrame(tab, text="Sentiment Distribution", padding=10)
        sentiment_frame.pack(fill="x", padx=10, pady=5)
        
        for sentiment, count in self.sentiment_counts.items():
            ttk.Label(sentiment_frame, text=f"{sentiment}: {count} reviews").pack(anchor="w")

        # Top Positive Aspects
        positive_frame = ttk.LabelFrame(tab, text="Top 5 Positive Aspects (What Customers Like)", padding=10)
        positive_frame.pack(fill="x", padx=10, pady=5)
        
        for aspect, count in self.top_positive:
            ttk.Label(positive_frame, text=f"- {aspect.title()} (mentioned {count} times)").pack(anchor="w")
            
        # Top Negative Aspects
        negative_frame = ttk.LabelFrame(tab, text="Top 5 Negative Aspects (What Customers Dislike)", padding=10)
        negative_frame.pack(fill="x", padx=10, pady=5)
        
        for aspect, count in self.top_negative:
            ttk.Label(negative_frame, text=f"- {aspect.title()} (mentioned {count} times)").pack(anchor="w")

    def populate_viz_tab(self, tab):
        """Fills the visualization tab with a bar chart and word cloud."""
        # Bar Chart for Sentiment
        fig1, ax1 = plt.subplots(figsize=(5, 4), dpi=100)
        self.sentiment_counts.plot(kind='bar', ax=ax1, color=['#4CAF50', '#F44336', '#FFC107'])
        ax1.set_title("Sentiment Distribution of Reviews")
        ax1.set_ylabel("Number of Reviews")
        ax1.tick_params(axis='x', rotation=0)
        plt.tight_layout()
        
        canvas1 = FigureCanvasTkAgg(fig1, master=tab)
        canvas1.draw()
        canvas1.get_tk_widget().pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Word Cloud for Aspects
        fig2, ax2 = plt.subplots(figsize=(5, 4), dpi=100)
        try:
            wordcloud = WordCloud(width=400, height=300, background_color='white').generate(self.wordcloud_text)
            ax2.imshow(wordcloud, interpolation='bilinear')
        except ValueError:
            ax2.text(0.5, 0.5, "Not enough data for word cloud", ha='center', va='center')
        ax2.set_title("Frequently Mentioned Aspects")
        ax2.axis('off')
        plt.tight_layout()
        
        canvas2 = FigureCanvasTkAgg(fig2, master=tab)
        canvas2.draw()
        canvas2.get_tk_widget().pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

    def populate_recommendations_tab(self, tab):
        """Fills the recommendations tab with actionable insights."""
        recommendations_frame = ttk.LabelFrame(tab, text="Insights and Recommendations", padding=10)
        recommendations_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Create text content
        recommendations_text = tk.Text(recommendations_frame, wrap="word", font=("Arial", 11), borderwidth=0, highlightthickness=0)
        recommendations_text.pack(fill="both", expand=True, padx=5, pady=5)
        
        # --- Strengths Section ---
        recommendations_text.insert(tk.END, "Key Strengths to Emphasize:\n", "h1")
        for aspect, count in self.top_positive:
            recommendations_text.insert(tk.END, f"  • {aspect.title()}: This is a major driver of customer satisfaction. Marketing and future development should continue to highlight this feature.\n")
        recommendations_text.insert(tk.END, "\n")
        
        # --- Areas for Improvement Section ---
        recommendations_text.insert(tk.END, "Actionable Areas for Improvement:\n", "h1")
        for aspect, count in self.top_negative:
            recommendations_text.insert(tk.END, f"  • {aspect.title()}: A significant number of users express frustration here. This should be a high-priority area for the engineering and design teams to address in the next iteration.\n")
        
        # --- General Summary ---
        recommendations_text.insert(tk.END, "\n\nOverall Summary:\n", "h1")
        pos_count = self.sentiment_counts.get('Positive', 0)
        neg_count = self.sentiment_counts.get('Negative', 0)
        summary_line = f"The overall sentiment is generally positive ({pos_count} vs {neg_count} negative). Customers love the core experience driven by features like '{self.top_positive[0][0].title()}', but usability is hampered by issues such as '{self.top_negative[0][0].title()}'."
        recommendations_text.insert(tk.END, summary_line)
        
        # Configure text styles and disable editing
        recommendations_text.tag_configure("h1", font=("Arial", 13, "bold"), spacing1=10)
        recommendations_text.config(state="disabled")


if __name__ == "__main__":
    app = SentimentDashboard()
    app.mainloop()