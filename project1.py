import ast
import operator
import random
import re
import sys
import datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


INTENTS: dict[str, dict] = {

    "greeting": {
        "keywords": {"hello", "hi", "hey", "howdy", "greetings",
                     "good morning", "good afternoon", "good evening",
                     "good night", "what's up", "sup"},
        "responses": [
            "Hey there! Great to see you - I'm AXON. How can I help?",
            "Hello! AXON online and ready. What's on your mind?",
            "Hi! Glad you stopped by. Ask me anything!",
            "Greetings, human! AXON at your service.",
        ],
    },

    "wellbeing_query": {
        "keywords": {"how are you", "how do you do", "are you okay",
                     "how's it going", "how are things", "you alright"},
        "responses": [
            "Running at 100 % capacity - thanks for asking! How about you?",
            "All circuits nominal! I'm doing great. What about you?",
            "Honestly? Pretty good for a chatbot. Ready to help!",
        ],
    },

    "name_query": {
        "keywords": {"what is your name", "what's your name",
                     "who are you", "your name", "tell me your name"},
        "responses": [
            "I'm AXON - your rule-based AI companion!",
            "The name's AXON. Think of me as your digital assistant.",
            "Call me AXON. Nice to meet you!",
        ],
    },

    "capabilities_query": {
        "keywords": {"what can you do", "what do you do", "help",
                     "capabilities", "features", "how can you help",
                     "what are you capable of", "show me what you can do"},
        "responses": [
            (
                "Here's what I can do:\n"
                "    Chat about common topics\n"
                "    Tell you the current time & date\n"
                "    Share a motivational quote\n"
                "    Tell a (bad) joke\n"
                "    Do basic math for you\n"
                "    Explain what AI is\n"
                "    Answer questions about myself\n"
                "Just type naturally - I'll do my best!"
            ),
        ],
    },

    "gratitude": {
        "keywords": {"thanks", "thank you", "thank u", "many thanks",
                     "thx", "cheers", "appreciate it", "much appreciated"},
        "responses": [
            "You're very welcome! Anything else I can help with?",
            "Happy to help! Don't hesitate to ask more.",
            "Anytime! That's what I'm here for.",
            "No problem at all - it's my pleasure!",
        ],
    },

    "time_query": {
        "keywords": {"what time", "current time", "what's the time",
                     "time now", "tell me the time"},
        "responses": [],
    },

    "date_query": {
        "keywords": {"what date", "today's date", "what day is it",
                     "current date", "what's today", "day today"},
        "responses": [],
    },

    "joke": {
        "keywords": {"joke", "tell me a joke", "make me laugh",
                     "funny", "say something funny"},
        "responses": [
            "Why do programmers prefer dark mode?\n  Because light attracts bugs!",
            "I told my code a joke once... it crashed. Tough crowd.",
            "Why did the AI go to school?\n  To improve its deep learning!",
            "How many programmers does it take to change a light bulb?\n"
            "  None - that's a hardware problem.",
            "A SQL query walks into a bar, walks up to two tables and asks...\n"
            "  'Can I join you?'",
        ],
    },

    "motivation": {
        "keywords": {"motivate me", "motivation", "inspire me",
                     "quote", "give me a quote", "encouragement",
                     "i need motivation", "cheer me up"},
        "responses": [
            '"The only way to do great work is to love what you do." - Steve Jobs',
            '"In the middle of every difficulty lies opportunity." - Albert Einstein',
            '"It always seems impossible until it\'s done." - Nelson Mandela',
            '"Code is like humour. When you have to explain it, it\'s bad." - Cory House',
            '"The best time to plant a tree was 20 years ago. The second best is now." - Proverb',
        ],
    },

    "ai_explanation": {
        "keywords": {"what is ai", "what is artificial intelligence",
                     "explain ai", "define ai", "tell me about ai",
                     "how does ai work"},
        "responses": [
            (
                "Artificial Intelligence (AI) is the simulation of human-like\n"
                "intelligence in machines. It includes sub-fields such as:\n"
                "  - Machine Learning  : systems that learn from data\n"
                "  - Deep Learning     : neural networks with many layers\n"
                "  - NLP               : understanding human language\n"
                "  - Rule-Based AI     : that's me! Logic without learning"
            ),
        ],
    },

    "math": {
        "keywords": {"calculate", "compute", "math", "what is",
                     "plus", "minus", "times", "divided by",
                     "add", "subtract", "multiply", "divide"},
        "responses": [],
    },

    "creator_query": {
        "keywords": {"who made you", "who created you", "who built you",
                     "your creator", "who is your developer"},
        "responses": [
            "I was built by a passionate Computer Science student as an internship project.",
            "A CS student created me to demonstrate rule-based AI principles. Pretty cool, right?",
        ],
    },

    "age_query": {
        "keywords": {"how old are you", "your age", "when were you born",
                     "when were you created"},
        "responses": [
            "I was born this year - practically brand new!",
            "I'm fresh out of the lab. Age: 0. Experience: growing fast!",
        ],
    },

    "farewell": {
        "keywords": {"bye", "goodbye", "exit", "quit", "see you",
                     "see ya", "later", "take care", "farewell", "ciao"},
        "responses": [],
    },
}


FALLBACK_RESPONSES: list[str] = [
    "Hmm, I'm not sure I understand. Could you rephrase that?",
    "I don't have an answer for that yet - I'm still learning (kind of)!",
    "That's a new one! Try asking me something else.",
    "Interesting question, but it's outside my current knowledge. Anything else?",
]


_MATH_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def sanitise(raw_input: str) -> str:
    return raw_input.strip().lower()


def detect_intent(user_text: str) -> str | None:
    for intent_name, intent_data in INTENTS.items():
        for keyword in intent_data["keywords"]:
            if re.search(r"\b" + re.escape(keyword) + r"\b", user_text):
                return intent_name
    return None


def _evaluate_node(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _MATH_OPERATORS:
        return _MATH_OPERATORS[type(node.op)](
            _evaluate_node(node.left), _evaluate_node(node.right)
        )
    if isinstance(node, ast.UnaryOp) and type(node.op) in _MATH_OPERATORS:
        return _MATH_OPERATORS[type(node.op)](_evaluate_node(node.operand))
    raise ValueError("unsupported expression")


def safe_evaluate(expression: str):
    parsed = ast.parse(expression, mode="eval")
    return _evaluate_node(parsed.body)


def try_evaluate_math(text: str) -> str | None:
    phrase_replacements = [
        ("multiplied by", "*"),
        ("divided by", "/"),
        ("plus", "+"),
        ("add", "+"),
        ("minus", "-"),
        ("subtract", "-"),
        ("times", "*"),
        ("multiply", "*"),
        ("divide", "/"),
        ("what is", ""),
        ("calculate", ""),
        ("compute", ""),
        ("x", "*"),
    ]

    normalised = text
    for word, symbol in phrase_replacements:
        normalised = re.sub(r"\b" + re.escape(word) + r"\b", symbol, normalised)

    expression_match = re.search(r"[\d\s\+\-\*\/\.\(\)]+", normalised)
    if not expression_match:
        return None

    expression = expression_match.group().strip()
    if not expression or not any(ch.isdigit() for ch in expression):
        return None

    try:
        result = safe_evaluate(expression)
    except (ValueError, SyntaxError, TypeError, ZeroDivisionError):
        return None

    if isinstance(result, float) and result.is_integer():
        result = int(result)
    return f"{expression} = {result}"


def get_response(intent_name: str, context: dict) -> str:
    if intent_name == "time_query":
        now = datetime.datetime.now().strftime("%H:%M:%S")
        return f"The current time is {now}."

    if intent_name == "date_query":
        today = datetime.datetime.now().strftime("%A, %d %B %Y")
        return f"Today is {today}."

    if intent_name == "math":
        result = try_evaluate_math(context.get("last_input", ""))
        if result:
            return result
        return (
            "I can handle basic arithmetic! Try something like:\n"
            "  'calculate 12 times 7'  or  '250 divided by 5'"
        )

    if intent_name == "farewell":
        name_part = f", {context['user_name']}" if context.get("user_name") else ""
        return f"FAREWELL_SIGNAL:{name_part}"

    pool = INTENTS[intent_name]["responses"]
    if not pool:
        return random.choice(FALLBACK_RESPONSES)

    reply = random.choice(pool)

    if context.get("user_name") and intent_name in ("greeting", "wellbeing_query"):
        reply = f"{context['user_name'].capitalize()}, " + reply[0].lower() + reply[1:]

    return reply


def try_learn_name(user_text: str, context: dict) -> bool:
    patterns = [
        r"my name is\s+(\w+)",
        r"i am\s+(\w+)",
        r"i'm\s+(\w+)",
        r"call me\s+(\w+)",
        r"people call me\s+(\w+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, user_text)
        if match:
            context["user_name"] = match.group(1).capitalize()
            return True
    return False


DIVIDER = "─" * 52


def print_welcome() -> None:
    print("\n" + "═" * 52)
    print("  ██████████████████████████████████████████████")
    print("  ██                                          ██")
    print("  ██          A X O N  C H A T B O T          ██")
    print("  ██       Rule-Based AI   •   Python 3       ██")
    print("  ██                                          ██")
    print("  ██████████████████████████████████████████████")
    print("═" * 52)
    print("  Welcome! I'm AXON - your AI internship buddy.")
    print("  Type 'help' to see what I can do.")
    print("  Type 'bye' or 'exit' whenever you want to leave.")
    print(DIVIDER + "\n")


def print_goodbye(name_part: str) -> None:
    print("\n" + DIVIDER)
    print(f"  AXON: Goodbye{name_part}! It was great chatting with you.")
    print("  Session ended. Have an awesome day!")
    print(DIVIDER + "\n")


def axon_says(message: str) -> None:
    print(f"\n  AXON: {message}\n")


def run_chatbot() -> None:
    print_welcome()

    context: dict = {
        "user_name": None,
        "last_input": "",
        "turn_count": 0,
    }

    while True:
        try:
            raw = input("  You: ")
        except (KeyboardInterrupt, EOFError):
            print_goodbye(f", {context['user_name']}" if context["user_name"] else "")
            break

        clean = sanitise(raw)
        context["last_input"] = clean
        context["turn_count"] += 1

        if not clean:
            axon_says("(I didn't catch that - please type something!)")
            continue

        if try_learn_name(clean, context):
            axon_says(
                f"Nice to meet you, {context['user_name']}! "
                "I'll remember your name for our session."
            )
            continue

        intent = detect_intent(clean)

        if intent is None:
            axon_says(random.choice(FALLBACK_RESPONSES))
            continue

        response = get_response(intent, context)

        if response.startswith("FAREWELL_SIGNAL:"):
            name_part = response.split(":", 1)[1]
            print_goodbye(name_part)
            break

        axon_says(response)


if __name__ == "__main__":
    run_chatbot()
