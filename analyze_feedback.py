import sqlite3
import pandas as pd
import os
from openai import OpenAI
from dotenv import load_dotenv

# --- SETUP: Load API Key from .env file ---
load_dotenv() # This command finds and loads the variables from your .env file

try:
    # Initialize the client by reading the environment variable
    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    # A quick check to see if the key was actually loaded
    if client.api_key is None:
        raise TypeError
    print("✅ Successfully initialized OpenAI client from .env file.")
except TypeError:
    print("🔴 ERROR: OPENAI_API_KEY not found.")
    print("   Please ensure you have a '.env' file in the same folder with the line:")
    print('   OPENAI_API_KEY="your_api_key_here"')
    exit()

# --- FUNCTIONS ---
# (The rest of your code stays exactly the same)
# ...


# --- FUNCTIONS ---
# (The rest of your code stays the same)
# ...
# --- FUNCTIONS ---

def load_reviews_from_db(db_file="feedback.db"):
    """Connects to the SQLite DB and loads reviews into a pandas DataFrame."""
    try:
        conn = sqlite3.connect(db_file)
        # SQL query to select all reviews
        query = "SELECT id, review_text FROM reviews"
        df = pd.read_sql_query(query, conn)
        print(f"✅ Successfully loaded {len(df)} reviews from '{db_file}'.")
        return df
    except sqlite3.Error as e:
        print(f"🔴 Database error: {e}")
        return pd.DataFrame() # Return empty DataFrame on error
    finally:
        if conn:
            conn.close()

def get_sentiment(review_text):
    """
    Analyzes the sentiment of a single review using the OpenAI API.
    Returns 'Positive', 'Negative', or 'Neutral'.
    """
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a sentiment analysis expert. Classify the following review. Your response must be one of these three words: Positive, Negative, or Neutral."},
                {"role": "user", "content": review_text}
            ],
            temperature=0, # Low temperature for consistent, deterministic output
            max_tokens=5
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"🔴 Error getting sentiment: {e}")
        return "Error"

def extract_aspects(review_text):
    """
    Extracts specific product features or aspects from a single review using the OpenAI API.
    """
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are an expert in product review analysis. Identify specific product features or aspects mentioned in the following review. List them separated by commas. If no specific aspects are mentioned, respond with 'None'."},
                {"role": "user", "content": review_text}
            ],
            temperature=0,
            max_tokens=50
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"🔴 Error extracting aspects: {e}")
        return "Error"

# --- MAIN EXECUTION ---

# --- MAIN EXECUTION ---
# --- MAIN EXECUTION ---
# --- MAIN EXECUTION ---
if __name__ == "__main__":
    db_file = "feedback.db"

    # Load the data from the database file
    reviews_df = load_reviews_from_db(db_file)

    # Check if the dataframe is not empty before starting the analysis
    if not reviews_df.empty:
        # Initialize lists to store the results
        sentiments = []
        aspects = []

        print("\n🚀 Starting analysis... (This may take a few minutes for 79 reviews)")
        
        # Loop through each review and analyze it
        for index, row in reviews_df.iterrows():
            review_id = row['id']
            review_text = row['review_text']
            
            print(f"  -> Processing review #{review_id}...")
            
            # Get sentiment and aspects from the API
            sentiment_result = get_sentiment(review_text)
            aspects_result = extract_aspects(review_text)
            
            # Add results to our lists
            sentiments.append(sentiment_result)
            aspects.append(aspects_result)

        # Add the new data to the DataFrame
        reviews_df['sentiment'] = sentiments
        reviews_df['aspects'] = aspects

        # Save the results to a CSV file for future use
        output_file = "analyzed_feedback.csv"
        reviews_df.to_csv(output_file, index=False)

        print(f"\n✅ Analysis complete! Results saved to '{output_file}'.")
        print("\n--- First 5 Rows of Analyzed Data ---")
        print(reviews_df.head())
        print("---------------------------------------")
    else:
        print("🔴 No reviews were loaded, stopping script.")