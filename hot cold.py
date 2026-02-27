import random
import os
import streamlit as st
import streamlit.components.v1 as components

# Must be the first Streamlit command
st.set_page_config(page_title="Hot & Cold Number Guesser", layout="centered")

# --- Custom CSS for Styling ---
st.markdown("""
<style>
/* Dark Purple Gradient Background */
.stApp {
    background: linear-gradient(135deg, #4A148C 0%, #6A1B9A 100%);
    color: white;
}

/* Big White Text overrides */
h1, h2, h3, p, div, span, label {
    color: white !important;
}

/* Rounded Blue Guess Button styling (Form Submit Button) */
div[data-testid="stFormSubmitButton"] button {
    background-color: #007bff !important;
    color: white !important;
    border-radius: 20px !important;
    border: none !important;
    padding: 10px 24px !important;
    font-size: 16px !important;
    font-weight: bold !important;
    transition: background-color 0.3s !important;
}

div[data-testid="stFormSubmitButton"] button:hover {
    background-color: #0056b3 !important;
    color: white !important;
}

/* Restart Button styling (Standard Button) */
div[data-testid="stButton"] button {
    background-color: #dc3545 !important;
    color: white !important;
    border-radius: 20px !important;
    border: none !important;
    padding: 10px 24px !important;
    font-size: 16px !important;
    font-weight: bold !important;
    transition: background-color 0.3s !important;
}
div[data-testid="stButton"] button:hover {
    background-color: #c82333 !important;
    color: white !important;
}

/* Hint Box styling base */
.hint-box {
    padding: 15px;
    border-radius: 10px;
    text-align: center;
    font-size: 20px;
    font-weight: bold;
    margin: 20px 0;
}
</style>
""", unsafe_allow_html=True)

# --- Game Logic & State Management ---

HIGHSCORE_FILE = "highscores.txt"

def load_highscore():
    if os.path.exists(HIGHSCORE_FILE):
        try:
            with open(HIGHSCORE_FILE, "r") as f:
                return int(f.read().strip())
        except ValueError:
            return float('inf')
    return float('inf')

def save_highscore(score):
    with open(HIGHSCORE_FILE, "w") as f:
        f.write(str(score))

# Initialize session state variables if they don't exist
if 'target_number' not in st.session_state:
    st.session_state.target_number = random.randint(1, 100)
    st.session_state.attempts = 0
    st.session_state.game_over = False
    st.session_state.hint_html = "<div class='hint-box' style='background-color: rgba(255,255,255,0.1);'>Waiting for your first guess...</div>"
    st.session_state.highscore = load_highscore()

# Initialize guess_input to None if it doesn't exist
if 'guess_input' not in st.session_state:
    st.session_state.guess_input = None

def restart_game():
    st.session_state.target_number = random.randint(1, 100)
    st.session_state.attempts = 0
    st.session_state.game_over = False
    st.session_state.hint_html = "<div class='hint-box' style='background-color: rgba(255,255,255,0.1);'>I'm thinking of a number from 1 to 100...</div>"
    st.session_state.guess_input = None

def process_guess():
    # Only process if the game is active
    if st.session_state.game_over:
        return

    guess = st.session_state.guess_input

    if guess is None or guess == 0:
        st.warning("Please enter a valid guess (1-100).", icon="⚠️")
        st.session_state.guess_input = None
        return

    if guess < 1 or guess > 100:
        st.warning("Your guess must be between 1 and 100!", icon="⚠️")
        st.session_state.guess_input = None
        return

    st.session_state.attempts += 1
    diff = abs(guess - st.session_state.target_number)

    # Dynamic Hint Colors
    if diff == 0:
        st.session_state.hint_html = f"<div class='hint-box' style='background-color: #28a745;'>🎉 YOU GOT IT! {guess} is correct! 🎉</div>"
        st.session_state.game_over = True
        st.session_state.show_confetti = True # Flag to trigger the component render
        
        if st.session_state.attempts < st.session_state.highscore:
            st.session_state.highscore = st.session_state.attempts
            save_highscore(st.session_state.highscore)
            st.toast("New High Score!", icon="🏆")
        else:
            st.toast("You Won!", icon="🎉")

    elif diff <= 5:
        st.session_state.hint_html = f"<div class='hint-box' style='background-color: #dc3545;'>{guess} is pretty close! Try again.</div>"
    elif diff <= 10:
        st.session_state.hint_html = f"<div class='hint-box' style='background-color: #fd7e14;'>{guess} is close.</div>"
    elif diff <= 20:
        st.session_state.hint_html = f"<div class='hint-box' style='background-color: #ffc107; color: black !important;'>{guess} is not that close, but try again!</div>"
    else:
        st.session_state.hint_html = f"<div class='hint-box' style='background-color: #007bff;'>{guess} is way off!</div>"

    # Force input to clear natively
    st.session_state.guess_input = None


# --- UI Layout ---

st.title("🔥 Hot & Cold Number Guesser ❄️")

# Top metrics
col1, col2 = st.columns(2)
with col1:
    hs_display = "None" if st.session_state.highscore == float('inf') else str(st.session_state.highscore)
    st.subheader(f"🏆 High Score: {hs_display}")
with col2:
    st.subheader(f"🎯 Attempts: {st.session_state.attempts}")

# The Input Form
# We use columns to group the input and the 'Guess' button smoothly
col_input, col_submit = st.columns([3, 1])

with col_input:
    st.number_input("Enter your guess (1-100):", min_value=1, max_value=100, step=1, value=None, key='guess_input', disabled=st.session_state.game_over, on_change=process_guess)

with col_submit:
    st.markdown("<br>", unsafe_allow_html=True) # Spacer to align the button with the input
    st.button("Guess", on_click=process_guess, disabled=st.session_state.game_over, use_container_width=True)

# Display the Hint HTML dynamically
st.markdown(st.session_state.hint_html, unsafe_allow_html=True)

# Restart Section
st.markdown("---")
st.button("Restart Game", on_click=restart_game)

# Render external JS Confetti if triggered
if st.session_state.get('show_confetti', False):
    components.html(
        """
        <script src="https://cdn.jsdelivr.net/npm/canvas-confetti@1.6.0/dist/confetti.browser.min.js"></script>
        <script>
            var duration = 3 * 1000;
            var end = Date.now() + duration;

            (function frame() {
              confetti({
                particleCount: 5,
                angle: 60,
                spread: 55,
                origin: { x: 0 },
                colors: ['#26ccff', '#a25afd', '#ff5e7e', '#88ff5a', '#fcff42', '#ffa62d', '#ff36ff']
              });
              confetti({
                particleCount: 5,
                angle: 120,
                spread: 55,
                origin: { x: 1 },
                colors: ['#26ccff', '#a25afd', '#ff5e7e', '#88ff5a', '#fcff42', '#ffa62d', '#ff36ff']
              });

              if (Date.now() < end) {
                requestAnimationFrame(frame);
              }
            }());
        </script>
        <audio autoplay>
            <source src="https://cdn.pixabay.com/download/audio/2022/03/10/audio_c8c8a73467.mp3?filename=tada-fanfare-a-6313.mp3" type="audio/mpeg">
        </audio>
        """,
        height=0,
        width=0,
    )
    # Clear the flag so it only runs once per win
    st.session_state.show_confetti = False
