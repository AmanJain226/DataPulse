import streamlit as st
from analyzer import load_csv, compute_stats
from visualizer import auto_graph
from ai_engine import generate_explanation, generate_sample_questions
import anthropic
from tts_engine import generate_audio

st.set_page_config(page_title="DataPulse", layout="wide")

# Custom CSS
st.markdown('''
    <style>
    .main { background-color: #0e1117; }
    h1 { color: #2E75B6; }
    .stButton>button {
        background-color: #2E75B6;
        color: white;
        border-radius: 8px;
        padding: 0.5rem 2rem;
        font-size: 1rem;
        width: 100%;
    }
    .stButton>button:hover {
        background-color: #1F4E79;
        color: white;
    }
    div[data-testid="metric-container"] {
        background-color: #1F2937;
        border-radius: 8px;
        padding: 10px;
    }
    </style>
''', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.title("DataPulse")
    st.markdown("*Upload your data. Feel the insight.*")
    st.markdown("---")
    st.markdown("### How It Works")
    st.markdown("1. Upload a CSV file")
    st.markdown("2. Pick your columns")
    st.markdown("3. Choose a graph type")
    st.markdown("4. Click Analyze")
    st.markdown("5. Read the AI explanation")
    st.markdown("6. Ask follow-up questions")
    st.markdown("---")
    st.markdown("Built for Senior Capstone 2025")

# Initialize session state
if "sample_questions" not in st.session_state:
    st.session_state.sample_questions = []
if "stats" not in st.session_state:
    st.session_state.stats = None
if "explanation" not in st.session_state:
    st.session_state.explanation = None
if "fig" not in st.session_state:
    st.session_state.fig = None
if "x_col" not in st.session_state:
    st.session_state.x_col = None
if "y_col" not in st.session_state:
    st.session_state.y_col = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Header
st.title("DataPulse")
st.subheader("Upload your data. Feel the insight.")
st.markdown("---")

# Step 1 — Upload
st.markdown("### Step 1 — Upload Your Data")
file = st.file_uploader("Upload a CSV file", type=["csv"])

if file:
  with st.spinner('Loading your data...'):
    df = load_csv(file)
    st.success(f"Loaded {len(df)} rows and {len(df.columns)} columns")
    with st.expander("Preview Data"):
        st.dataframe(df.head(10))
    st.markdown("---")

    # Step 2 — Select Columns
    st.markdown("### Step 2 — Configure Your Analysis")
    numerical_cols = df.select_dtypes(include=['number']).columns.tolist()

    col1, col2, col3 = st.columns(3)
    with col1:
        x_col = st.selectbox("X axis column", numerical_cols)
    with col2:
        y_col = st.selectbox("Y axis column", numerical_cols)
    with col3:
        graph_type = st.selectbox("Graph type", [
            "Scatter Plot",
            "Bar Chart",
            "Line Graph",
            "Histogram"
        ])
    st.markdown("---")

    # Step 3 — Analyze
    st.markdown("### Step 3 — Analyze")
    if st.button("Analyze", key="analyze_btn"):
        # Save everything to session state
        st.session_state.stats = compute_stats(df, x_col, y_col)
        st.session_state.fig = auto_graph(df, x_col, y_col, graph_type)
        st.session_state.x_col = x_col
        st.session_state.y_col = y_col
        st.session_state.chat_history = []  # reset chat on new analysis

        with st.spinner("DataPulse is analyzing your data..."):
            st.session_state.explanation = generate_explanation(
                st.session_state.stats, x_col, y_col, file.name
            )
        # Generate sample questions
        with st.spinner("Generating sample questions..."):
            st.session_state.sample_questions = generate_sample_questions(
            st.session_state.stats, 
            st.session_state.x_col, 
            st.session_state.y_col, 
            file.name
        )

    # Display results if they exist in session state
    if st.session_state.stats:
        stats = st.session_state.stats

        # Stats panel
        st.markdown("#### Stats Summary")
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric(f"Mean {st.session_state.x_col}", stats['mean_x'])
        c2.metric(f"Mean {st.session_state.y_col}", stats['mean_y'])
        c3.metric("Correlation", stats['correlation'])
        c4.metric("Trend", stats['trend'])
        c5.metric("Outliers", stats['outliers'])
        st.markdown("---")

        # Graph
        st.markdown(f"#### Graph")
        st.markdown(f'#### {graph_type} — {x_col} vs {y_col}')
        fig = auto_graph(df, x_col, y_col, graph_type)
        if fig:
            st.pyplot(fig)
        else:
            st.error("Could not generate graph. Try selecting different columns.")
        st.markdown("---")

        # AI Explanation
        st.markdown("#### AI Insight")
        explanation = generate_explanation(stats, x_col, y_col, file.name)
        st.write(f"Character count: {len(explanation)}")  # shows length
        st.markdown(st.session_state.explanation)
        st.markdown("---")

        # Text to Speech
        st.markdown("---")
        st.markdown("#### Listen to the AI Explanation")
        if st.button("Play Audio Explanation", key="tts_btn"):
            with st.spinner("Generating audio..."):
                audio_file = generate_audio(st.session_state.explanation)
            st.audio(audio_file, format="audio/mp3")
            st.success("Audio ready — press play above!")

        # Chat
        st.markdown("#### Chat With Your Data")
        col1, col2 = st.columns([4, 1])
        with col1:
            st.markdown("Ask any question about your data below")
        with col2:
            if st.button("Clear Chat", key="clear_chat"):
                st.session_state.chat_history = []
                st.rerun()
        st.caption(f"{len(st.session_state.chat_history)} messages in chat history — max 10")
        # Show chat history
        # Keep only the last 10 messages to prevent performance issues
        if len(st.session_state.chat_history) > 10:
            st.session_state.chat_history = st.session_state.chat_history[-10:]
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        # Sample Questions
        if st.session_state.sample_questions:
            st.markdown("#### Try Asking...")
            col1, col2, col3 = st.columns(3)
            cols = [col1, col2, col3]

            for i, question in enumerate(st.session_state.sample_questions):
                with cols[i]:
                    if st.button(question, key=f"sample_q_{i}"):
                        # Add question to chat as if user typed it
                        st.session_state.chat_history.append({
                            "role": "user",
                            "content": question
                        })

                        # Get AI response
                        from dotenv import load_dotenv
                        load_dotenv()
                        client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
                        chat_prompt = f"""
                        Dataset: {file.name}
                        Stats: {st.session_state.stats}
                        X column: {st.session_state.x_col}, Y column: {st.session_state.y_col}
                        User question: {question}
                        Answer using only the stats provided. Keep it short and student-friendly.
                        """
                        with st.spinner("Thinking..."):
                            chat_response = client.messages.create(
                                model="claude-sonnet-4-20250514",
                                max_tokens=500,
                                messages=[{"role": "user", "content": chat_prompt}]
                            )
                        response_text = chat_response.content[0].text
                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "content": response_text
                        })
                        st.rerun()

        st.markdown("---")
        # Chat input
        question = st.chat_input("Ask a follow-up question about your data...")
        if question:
            # Add user message to history
            st.session_state.chat_history.append({"role": "user", "content": question})

            # Get AI response
            from dotenv import load_dotenv
            load_dotenv()
            client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
            chat_prompt = f"""
            Dataset: {file.name}
            Stats: {st.session_state.stats}
            X column: {st.session_state.x_col}, Y column: {st.session_state.y_col}
            User question: {question}
            Answer using only the stats provided. Keep it short and student-friendly.
            """
            with st.spinner("Thinking..."):
                chat_response = client.messages.create(
                    model="claude-sonnet-4-20250514",
                    max_tokens=500,
                    messages=[{"role": "user", "content": chat_prompt}]
                )
            response_text = chat_response.content[0].text

            # Add AI response to history
            st.session_state.chat_history.append({"role": "assistant", "content": response_text})
            st.rerun()
            
if st.button('Reset', key='reset_btn'):
    st.session_state.stats = None
    st.session_state.explanation = None
    st.session_state.fig = None
    st.session_state.chat_history = []
    st.rerun()
            
st.markdown('---')
st.markdown('<center>Built by Aman Jain, Senior Capstone 2026</center>', unsafe_allow_html=True)

