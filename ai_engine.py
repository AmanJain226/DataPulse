import anthropic
import os
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
def generate_explanation(stats, x_col, y_col, dataset_name):
    try:
        prompt = f"""
        You are a data analyst explaining results to a high school student.
        Dataset: {dataset_name}
        X column: {x_col}
        Y column: {y_col}
        Mean {x_col}: {stats['mean_x']}
        Mean {y_col}: {stats['mean_y']}
        Correlation: {stats['correlation']}
        Trend: {stats['trend']}
        Outliers: {stats['outliers']}

        Based only on the stats above, generate:
        1. Three short insight cards (one sentence each)
        2. A 3-5 sentence plain English summary
        Keep the language simple and student-friendly.
        Make sure to complete the full response without cutting off.
        """

        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1500,
            messages=[{"role": "user", "content": prompt}]
        )

        # Check if response was cut off
        if message.stop_reason == "max_tokens":
            return message.content[0].text + "\n\n*Note: Explanation was trimmed due to length.*"

        return message.content[0].text

    except Exception as e:
        return f"AI Error: {str(e)}"

def generate_sample_questions(stats, x_col, y_col, dataset_name):
    try:
        prompt = f"""
        Dataset: {dataset_name}
        X column: {x_col}
        Y column: {y_col}
        Correlation: {stats['correlation']}
        Trend: {stats['trend']}

        Generate exactly 3 short follow-up questions a student might ask about this data.
        Each question should be one sentence and specific to this dataset.
        Return only the 3 questions, one per line, with no numbers or bullets.
        """

        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=200,
            messages=[{"role": "user", "content": prompt}]
        )

        # Split response into individual questions
        questions = [q.strip() for q in message.content[0].text.strip().split('\n') if q.strip()]
        return questions[:3]  # return max 3 questions

    except Exception as e:
        return [
            f"What is the strongest trend in this dataset?",
            f"What do the outliers in {x_col} suggest?",
            f"How does {x_col} relate to {y_col}?"
        ]