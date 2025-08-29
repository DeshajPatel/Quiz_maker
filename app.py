import re
import streamlit as st
import random
from datetime import datetime, timedelta

# Set page configuration
st.set_page_config(
    page_title="Quiz Master - Single Page",
    page_icon="❓",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 1.5rem;
    }
    .question-container {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .question-text {
        font-size: 1.3rem;
        font-weight: 600;
        margin-bottom: 1.5rem;
    }
    .timer {
        font-size: 1.3rem;
        font-weight: bold;
        color: #FF4B4B;
        text-align: center;
        margin: 1rem 0;
    }
    .score-display {
        font-size: 1.5rem;
        font-weight: bold;
        text-align: center;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .correct-answer {
        color: #28a745;
        font-weight: bold;
        margin-top: 1rem;
    }
    .incorrect-answer {
        color: #dc3545;
        font-weight: bold;
        margin-top: 1rem;
    }
    .navigation {
        display: flex;
        justify-content: space-between;
        margin-top: 2rem;
    }
    .stProgress .st-bo {
        background-color: #1E88E5;
    }
    .option {
        padding: 0.8rem;
        margin: 0.5rem 0;
        border-radius: 5px;
        cursor: pointer;
        transition: background-color 0.3s;
    }
    .option:hover {
        background-color: #e6e6e6;
    }
</style>
""", unsafe_allow_html=True)

def parse_quiz_content(content):
    """Parse quiz content and return questions with answers"""
    # Pattern for questions and options
    pattern = r"\*\*\d+\.\s*(.*?)\*\*\r?\n[a-d]\)\s*(.*?)\r?\n[a-d]\)\s*(.*?)\r?\n[a-d]\)\s*(.*?)\r?\n[a-d]\)\s*(.*?)(?=\r?\n|\Z)"
    matches = re.findall(pattern, content, re.DOTALL | re.IGNORECASE)

    questions = []
    for q, a, b, c, d in matches:
        questions.append({
            "question": q.strip(),
            "options": [a.strip(), b.strip(), c.strip(), d.strip()]
        })

    # Pattern for answer key
    answer_pattern = r"(\d+)\.\s*([a-dA-D])"
    answers = re.findall(answer_pattern, content)

    # Store only answer letters in correct order
    answers_dict = {int(num): ans.lower() for num, ans in answers}

    # Add answers to questions
    for i in range(len(questions)):
        qnum = i+1
        questions[i]["answer"] = answers_dict.get(qnum, "N/A")
        
    return questions

def main():
    # Header
    st.markdown('<h1 class="main-header">Quiz Master - Single Question View</h1>', unsafe_allow_html=True)
    
    # Initialize session state
    if 'questions' not in st.session_state:
        st.session_state.questions = []
    if 'user_answers' not in st.session_state:
        st.session_state.user_answers = {}
    if 'quiz_submitted' not in st.session_state:
        st.session_state.quiz_submitted = False
    if 'quiz_started' not in st.session_state:
        st.session_state.quiz_started = False
    if 'start_time' not in st.session_state:
        st.session_state.start_time = None
    if 'time_up' not in st.session_state:
        st.session_state.time_up = False
    if 'randomize' not in st.session_state:
        st.session_state.randomize = False
    if 'current_question' not in st.session_state:
        st.session_state.current_question = 0
    if 'show_feedback' not in st.session_state:
        st.session_state.show_feedback = False
    
    # Sidebar for quiz controls
    with st.sidebar:
        st.header("Quiz Settings")
        
        # File upload
        uploaded_file = st.file_uploader("Upload Quiz File", type=["txt"])
        
        # Randomization option
        st.session_state.randomize = st.checkbox("Randomize Questions", value=False)
        
        # Timer options
        timer_enabled = st.checkbox("Enable Timer", value=False)
        if timer_enabled:
            minutes = st.slider("Minutes", 1, 60, 20)
            quiz_duration = minutes * 60
        else:
            quiz_duration = None
            
        # Start quiz button
        if st.button("Start Quiz") and uploaded_file is not None:
            content = uploaded_file.read().decode("utf-8")
            st.session_state.questions = parse_quiz_content(content)
            if st.session_state.randomize:
                random.shuffle(st.session_state.questions)
            st.session_state.quiz_started = True
            st.session_state.quiz_submitted = False
            st.session_state.user_answers = {}
            st.session_state.start_time = datetime.now()
            st.session_state.time_up = False
            st.session_state.current_question = 0
            st.session_state.show_feedback = False
            st.rerun()
            
        # Reset quiz button
        if st.button("Reset Quiz"):
            st.session_state.quiz_started = False
            st.session_state.quiz_submitted = False
            st.session_state.user_answers = {}
            st.session_state.start_time = None
            st.session_state.time_up = False
            st.session_state.current_question = 0
            st.session_state.show_feedback = False
            st.rerun()
            
        # Display progress if quiz has started
        if st.session_state.quiz_started and not st.session_state.quiz_submitted:
            answered = len(st.session_state.user_answers)
            total = len(st.session_state.questions)
            progress = answered / total if total > 0 else 0
            st.progress(progress)
            st.write(f"Progress: {answered}/{total} questions answered")
            
            # Question navigation
            if total > 0:
                st.write("Navigate to question:")
                cols = st.columns(4)
                for i in range(min(4, total)):
                    with cols[i]:
                        if st.button(f"Q{i+1}", key=f"nav_{i}"):
                            st.session_state.current_question = i
                            st.session_state.show_feedback = False
                            st.rerun()
                
                if total > 4:
                    cols = st.columns(4)
                    for i in range(4, min(8, total)):
                        with cols[i-4]:
                            if st.button(f"Q{i+1}", key=f"nav_{i}"):
                                st.session_state.current_question = i
                                st.session_state.show_feedback = False
                                st.rerun()
    
    # Main quiz area
    if st.session_state.quiz_started and not st.session_state.quiz_submitted:
        # Timer display and logic
        if quiz_duration and st.session_state.start_time:
            elapsed = (datetime.now() - st.session_state.start_time).total_seconds()
            remaining = max(quiz_duration - elapsed, 0)
            
            if remaining <= 0:
                st.session_state.time_up = True
                st.session_state.quiz_submitted = True
                st.error("Time's up! Quiz submitted automatically.")
                st.rerun()
                
            # Display timer
            mins, secs = divmod(int(remaining), 60)
            st.markdown(f'<div class="timer">Time Remaining: {mins:02d}:{secs:02d}</div>', unsafe_allow_html=True)
        
        # Display current question
        if st.session_state.questions:
            current_idx = st.session_state.current_question
            q = st.session_state.questions[current_idx]
            
            st.markdown('<div class="question-container">', unsafe_allow_html=True)
            st.markdown(f'<div class="question-text">Q{current_idx+1}: {q["question"]}</div>', unsafe_allow_html=True)
            
            # Generate a unique key for the question
            key = f"q_{current_idx}"
            
            # Display options as radio buttons
            options = q["options"]
            option_labels = [f"{chr(97+j)}) {option}" for j, option in enumerate(options)]
            
            # Get current answer or set default
            current_answer = st.session_state.user_answers.get(key, None)
            
            # Display radio buttons
            user_answer = st.radio(
                "Select your answer:",
                option_labels,
                index=current_answer if current_answer is not None else None,
                key=key
            )
            
            # Check answer button
            if st.button("Check Answer", type="primary"):
                st.session_state.show_feedback = True
                
                # Store the answer index
                if user_answer:
                    answer_index = option_labels.index(user_answer)
                    st.session_state.user_answers[key] = answer_index
            
            # Show feedback if requested
            if st.session_state.show_feedback:
                # Convert answer letter to index (a=0, b=1, etc.)
                correct_answer_letter = q["answer"]
                correct_answer_index = ord(correct_answer_letter) - ord('a')
                
                # Get user's answer
                user_answer_index = st.session_state.user_answers.get(key, None)
                
                if user_answer_index is not None:
                    if user_answer_index == correct_answer_index:
                        st.markdown(f'<div class="correct-answer">✓ Correct! Well done.</div>', unsafe_allow_html=True)
                    else:
                        correct_option = option_labels[correct_answer_index]
                        st.markdown(f'<div class="incorrect-answer">✗ Incorrect. The correct answer is: {correct_option}</div>', unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Navigation buttons
            col1, col2, col3 = st.columns([1, 2, 1])
            
            with col1:
                if current_idx > 0:
                    if st.button("← Previous"):
                        st.session_state.current_question -= 1
                        st.session_state.show_feedback = False
                        st.rerun()
            
            with col2:
                # Show progress
                total = len(st.session_state.questions)
                st.write(f"Question {current_idx+1} of {total}")
            
            with col3:
                if current_idx < len(st.session_state.questions) - 1:
                    if st.button("Next →"):
                        st.session_state.current_question += 1
                        st.session_state.show_feedback = False
                        st.rerun()
                else:
                    if st.button("Submit Quiz", type="primary"):
                        st.session_state.quiz_submitted = True
                        st.rerun()
    
    # Display results after submission
    elif st.session_state.quiz_submitted and st.session_state.questions:
        st.header("Quiz Results")
        
        # Calculate score
        score = 0
        total = len(st.session_state.questions)
        
        for i, q in enumerate(st.session_state.questions):
            key = f"q_{i}"
            user_answer_index = st.session_state.user_answers.get(key, None)
            
            if user_answer_index is not None:
                # Convert answer letter to index (a=0, b=1, etc.)
                correct_answer_letter = q["answer"]
                correct_answer_index = ord(correct_answer_letter) - ord('a')
                
                if user_answer_index == correct_answer_index:
                    score += 1
        
        # Display score
        percentage = (score / total) * 100
        st.markdown(f'<div class="score-display">Your Score: {score}/{total} ({percentage:.1f}%)</div>', unsafe_allow_html=True)
        
        # Display detailed results
        st.subheader("Question Review")
        for i, q in enumerate(st.session_state.questions):
            key = f"q_{i}"
            user_answer_index = st.session_state.user_answers.get(key, None)
            
            # Convert answer letter to index (a=0, b=1, etc.)
            correct_answer_letter = q["answer"]
            correct_answer_index = ord(correct_answer_letter) - ord('a')
            
            # Determine if the answer was correct
            is_correct = user_answer_index == correct_answer_index if user_answer_index is not None else False
            
            # Display the question and answers with color coding
            st.markdown(f"**Q{i+1}: {q['question']}**")
            
            for j, option in enumerate(q["options"]):
                option_text = f"{chr(97+j)}) {option}"
                
                if j == correct_answer_index:
                    st.markdown(f'<p class="correct-answer">✓ {option_text} (Correct Answer)</p>', unsafe_allow_html=True)
                elif j == user_answer_index:
                    st.markdown(f'<p class="incorrect-answer">✗ {option_text} (Your Answer)</p>', unsafe_allow_html=True)
                else:
                    st.write(option_text)
            
            st.write("---")
    
    # Initial state - no quiz started
    else:
        st.info("👈 Upload a quiz file and click 'Start Quiz' to begin!")
        
        # Sample quiz format instructions
        with st.expander("How to format your quiz file"):
            st.write("""
            Your quiz text file should follow this format:
            
            **1. What is the capital of France?**
            a) London
            b) Paris
            c) Berlin
            d) Madrid
            
            **2. Which planet is known as the Red Planet?**
            a) Venus
            b) Jupiter
            c) Mars
            d) Saturn
            
            ... more questions ...
            
            Answer Key:
            1. b
            2. c
            ... etc.
            """)
        
        # Sample quiz download
        st.download_button(
            label="Download Sample Quiz File",
            data="""
**1. What is the capital of France?**
a) London
b) Paris
c) Berlin
d) Madrid

**2. Which planet is known as the Red Planet?**
a) Venus
b) Jupiter
c) Mars
d) Saturn

**3. What is the largest mammal in the world?**
a) Elephant
b) Blue Whale
c) Giraffe
d) Hippopotamus

**4. Which element has the chemical symbol 'O'?**
a) Gold
b) Oxygen
c) Osmium
d) Osmium

**5. Who wrote 'Romeo and Juliet'?**
a) Charles Dickens
b) William Shakespeare
c) Jane Austen
d) Mark Twain

Answer Key:
1. b
2. c
3. b
4. b
5. b
            """,
            file_name="sample_quiz.txt",
            mime="text/plain"
        )

if __name__ == "__main__":
    main()