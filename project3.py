import os
import re
import textwrap


CATALOGUE: list[dict] = [
    {
        "id": 1,
        "title": "Python for Absolute Beginners",
        "category": "programming",
        "tags": {"python", "beginner", "programming", "scripting", "syntax"},
        "description": (
            "A gentle introduction to Python covering variables, loops, "
            "functions, and file I/O with hands-on mini-projects."
        ),
        "level": "beginner",
        "duration_hours": 12,
    },
    {
        "id": 2,
        "title": "Data Science with Python",
        "category": "data",
        "tags": {"python", "data", "pandas", "numpy", "analysis", "statistics"},
        "description": (
            "End-to-end data science workflow: data cleaning, exploratory "
            "analysis, visualisation, and basic predictive modelling."
        ),
        "level": "intermediate",
        "duration_hours": 28,
    },
    {
        "id": 3,
        "title": "Machine Learning A–Z",
        "category": "machine learning",
        "tags": {"ml", "machine learning", "scikit-learn", "regression",
                 "classification", "python", "algorithms"},
        "description": (
            "Covers supervised and unsupervised learning algorithms with "
            "real-world datasets and scikit-learn implementation."
        ),
        "level": "intermediate",
        "duration_hours": 40,
    },
    {
        "id": 4,
        "title": "Deep Learning with TensorFlow",
        "category": "deep learning",
        "tags": {"deep learning", "neural networks", "tensorflow", "keras",
                 "cnn", "rnn", "python"},
        "description": (
            "Build and train neural networks for image recognition, "
            "sequence modelling, and natural language tasks."
        ),
        "level": "advanced",
        "duration_hours": 50,
    },
    {
        "id": 5,
        "title": "Natural Language Processing Fundamentals",
        "category": "nlp",
        "tags": {"nlp", "text", "language", "tokenisation", "transformers",
                 "python", "machine learning"},
        "description": (
            "Learn how machines understand language: tokenisation, sentiment "
            "analysis, named entity recognition, and BERT fine-tuning."
        ),
        "level": "intermediate",
        "duration_hours": 35,
    },
    {
        "id": 6,
        "title": "Web Development with Django",
        "category": "web",
        "tags": {"web", "django", "python", "backend", "database", "api", "rest"},
        "description": (
            "Build production-ready web applications and REST APIs with "
            "Django, PostgreSQL, and Django REST Framework."
        ),
        "level": "intermediate",
        "duration_hours": 30,
    },
    {
        "id": 7,
        "title": "React and Modern JavaScript",
        "category": "web",
        "tags": {"react", "javascript", "frontend", "web", "components",
                 "state management", "ui"},
        "description": (
            "Master React hooks, component design, state management with "
            "Redux, and integration with REST APIs."
        ),
        "level": "intermediate",
        "duration_hours": 25,
    },
    {
        "id": 8,
        "title": "Data Visualisation with Tableau",
        "category": "data",
        "tags": {"data", "visualisation", "tableau", "dashboards",
                 "business intelligence", "analytics"},
        "description": (
            "Design interactive dashboards and business intelligence "
            "reports using Tableau Desktop and Tableau Public."
        ),
        "level": "beginner",
        "duration_hours": 15,
    },
    {
        "id": 9,
        "title": "SQL and Database Design",
        "category": "database",
        "tags": {"sql", "database", "postgresql", "queries", "schema",
                 "joins", "data"},
        "description": (
            "Relational database fundamentals: schema design, complex "
            "queries, indexing, and performance optimisation."
        ),
        "level": "beginner",
        "duration_hours": 18,
    },
    {
        "id": 10,
        "title": "Cloud Computing with AWS",
        "category": "cloud",
        "tags": {"aws", "cloud", "ec2", "s3", "lambda", "devops",
                 "infrastructure", "deployment"},
        "description": (
            "Core AWS services: compute, storage, networking, and "
            "serverless architecture for scalable applications."
        ),
        "level": "intermediate",
        "duration_hours": 32,
    },
    {
        "id": 11,
        "title": "Docker and Kubernetes",
        "category": "devops",
        "tags": {"docker", "kubernetes", "containers", "devops",
                 "deployment", "microservices", "cloud"},
        "description": (
            "Containerise applications with Docker and orchestrate them "
            "at scale with Kubernetes on any cloud provider."
        ),
        "level": "intermediate",
        "duration_hours": 24,
    },
    {
        "id": 12,
        "title": "Cybersecurity Essentials",
        "category": "security",
        "tags": {"security", "cybersecurity", "networking", "ethical hacking",
                 "cryptography", "firewalls", "linux"},
        "description": (
            "Fundamentals of network security, ethical hacking, "
            "cryptography, and incident response."
        ),
        "level": "beginner",
        "duration_hours": 20,
    },
    {
        "id": 13,
        "title": "Linux System Administration",
        "category": "systems",
        "tags": {"linux", "bash", "scripting", "systems", "administration",
                 "shell", "devops"},
        "description": (
            "Master the Linux command line, shell scripting, process "
            "management, and system monitoring."
        ),
        "level": "beginner",
        "duration_hours": 16,
    },
    {
        "id": 14,
        "title": "Computer Vision with OpenCV",
        "category": "computer vision",
        "tags": {"computer vision", "opencv", "image processing", "python",
                 "deep learning", "cnn", "detection"},
        "description": (
            "Image processing fundamentals, feature extraction, object "
            "detection, and real-time video analysis."
        ),
        "level": "advanced",
        "duration_hours": 38,
    },
    {
        "id": 15,
        "title": "Reinforcement Learning in Practice",
        "category": "machine learning",
        "tags": {"reinforcement learning", "rl", "machine learning",
                 "python", "agents", "rewards", "deep learning"},
        "description": (
            "Build agents that learn from interaction: Q-learning, "
            "policy gradients, and deep RL with OpenAI Gym."
        ),
        "level": "advanced",
        "duration_hours": 45,
    },
    {
        "id": 16,
        "title": "Statistics for Data Science",
        "category": "data",
        "tags": {"statistics", "probability", "data", "hypothesis testing",
                 "distributions", "regression", "analysis"},
        "description": (
            "Probability theory, statistical inference, hypothesis testing, "
            "and regression analysis for data practitioners."
        ),
        "level": "beginner",
        "duration_hours": 22,
    },
    {
        "id": 17,
        "title": "Big Data with Apache Spark",
        "category": "big data",
        "tags": {"big data", "spark", "hadoop", "data", "python",
                 "distributed", "analytics"},
        "description": (
            "Process petabyte-scale datasets with PySpark, Spark SQL, "
            "and MLlib on distributed clusters."
        ),
        "level": "advanced",
        "duration_hours": 36,
    },
    {
        "id": 18,
        "title": "iOS App Development with Swift",
        "category": "mobile",
        "tags": {"ios", "swift", "mobile", "xcode", "app development",
                 "ui", "apple"},
        "description": (
            "Build native iOS applications with Swift and SwiftUI, "
            "covering navigation, persistence, and App Store deployment."
        ),
        "level": "intermediate",
        "duration_hours": 30,
    },
    {
        "id": 19,
        "title": "Android Development with Kotlin",
        "category": "mobile",
        "tags": {"android", "kotlin", "mobile", "app development",
                 "ui", "jetpack", "google"},
        "description": (
            "Create modern Android apps with Kotlin, Jetpack Compose, "
            "Room database, and REST API integration."
        ),
        "level": "intermediate",
        "duration_hours": 28,
    },
    {
        "id": 20,
        "title": "Blockchain and Smart Contracts",
        "category": "blockchain",
        "tags": {"blockchain", "ethereum", "solidity", "smart contracts",
                 "web3", "cryptocurrency", "decentralised"},
        "description": (
            "Understand blockchain fundamentals and write, test, and "
            "deploy Ethereum smart contracts with Solidity."
        ),
        "level": "intermediate",
        "duration_hours": 27,
    },
    {
        "id": 21,
        "title": "Graph Neural Networks",
        "category": "deep learning",
        "tags": {"gnn", "graph", "neural networks", "deep learning",
                 "python", "machine learning", "pytorch"},
        "description": (
            "Learn how to apply neural networks to graph-structured data "
            "for social networks, molecules, and knowledge graphs."
        ),
        "level": "advanced",
        "duration_hours": 40,
    },
    {
        "id": 22,
        "title": "Time Series Forecasting",
        "category": "data",
        "tags": {"time series", "forecasting", "statistics", "data",
                 "python", "arima", "lstm"},
        "description": (
            "Predict future values from sequential data using classical "
            "methods (ARIMA) and deep learning (LSTM)."
        ),
        "level": "intermediate",
        "duration_hours": 24,
    },
    {
        "id": 23,
        "title": "API Design and Development",
        "category": "web",
        "tags": {"api", "rest", "fastapi", "python", "web", "backend",
                 "microservices"},
        "description": (
            "Design and build production REST APIs with FastAPI, "
            "authentication, rate limiting, and OpenAPI documentation."
        ),
        "level": "intermediate",
        "duration_hours": 20,
    },
    {
        "id": 24,
        "title": "Git and Version Control",
        "category": "tools",
        "tags": {"git", "version control", "github", "collaboration",
                 "devops", "branching", "workflow"},
        "description": (
            "Master Git workflows: branching, merging, rebasing, "
            "pull requests, and CI/CD integration with GitHub Actions."
        ),
        "level": "beginner",
        "duration_hours": 8,
    },
    {
        "id": 25,
        "title": "Generative AI and Prompt Engineering",
        "category": "ai",
        "tags": {"generative ai", "llm", "prompt engineering", "chatgpt",
                 "ai", "language models", "machine learning"},
        "description": (
            "Understand large language models and master prompt engineering "
            "techniques for real-world business applications."
        ),
        "level": "beginner",
        "duration_hours": 14,
    },
    {
        "id": 26,
        "title": "MLOps and Model Deployment",
        "category": "machine learning",
        "tags": {"mlops", "deployment", "docker", "cloud", "machine learning",
                 "monitoring", "pipelines"},
        "description": (
            "Take ML models from notebook to production: packaging, "
            "serving, monitoring, and automated retraining pipelines."
        ),
        "level": "advanced",
        "duration_hours": 33,
    },
    {
        "id": 27,
        "title": "Data Engineering with Apache Kafka",
        "category": "data",
        "tags": {"kafka", "data engineering", "streaming", "data",
                 "pipelines", "big data", "real-time"},
        "description": (
            "Build real-time data pipelines with Apache Kafka: topics, "
            "producers, consumers, and stream processing."
        ),
        "level": "advanced",
        "duration_hours": 30,
    },
    {
        "id": 28,
        "title": "UX Design Fundamentals",
        "category": "design",
        "tags": {"ux", "design", "ui", "figma", "prototyping",
                 "user research", "wireframing"},
        "description": (
            "Learn user-centred design: research methods, wireframing, "
            "prototyping, and usability testing with Figma."
        ),
        "level": "beginner",
        "duration_hours": 18,
    },
    {
        "id": 29,
        "title": "Ethical AI and Responsible Machine Learning",
        "category": "ai",
        "tags": {"ethics", "ai", "fairness", "bias", "machine learning",
                 "responsible ai", "governance"},
        "description": (
            "Examine bias, fairness, transparency, and accountability in "
            "AI systems, with frameworks for responsible deployment."
        ),
        "level": "beginner",
        "duration_hours": 10,
    },
    {
        "id": 30,
        "title": "Quantum Computing Basics",
        "category": "quantum",
        "tags": {"quantum", "quantum computing", "qiskit", "algorithms",
                 "physics", "computing", "ibm"},
        "description": (
            "Introduction to quantum bits, gates, entanglement, and "
            "quantum algorithms using IBM Qiskit."
        ),
        "level": "advanced",
        "duration_hours": 20,
    },
]


DIVIDER_THIN  = "-" * 60
DIVIDER_THICK = "=" * 60
WRAP_WIDTH    = 56


def normalise_input(raw_text: str) -> set[str]:
    tokens: set[str] = set()

    parts = re.split(r"[,\s]+", raw_text.strip().lower())

    for part in parts:
        cleaned = re.sub(r"[^a-z\s\-]", "", part).strip()
        if len(cleaned) >= 2 and not cleaned.isdigit():
            tokens.add(cleaned)

    return tokens


def matched_tags(user_tokens: set[str], course: dict) -> set[str]:
    return {
        tag for tag in course["tags"]
        if set(tag.split()) <= user_tokens
    }


def compute_similarity(user_tokens: set[str], course: dict) -> float:
    if not user_tokens:
        return 0.0

    course_tags: set[str] = course["tags"]
    matched = matched_tags(user_tokens, course)

    denominator = max(len(user_tokens), len(course_tags))
    base_score = len(matched) / denominator if denominator > 0 else 0.0

    category_tokens = set(re.split(r"\s+", course["category"].lower()))
    category_bonus = 0.15 if user_tokens & category_tokens else 0.0

    title_tokens = set(re.split(r"\s+", course["title"].lower()))
    title_tokens = {t.strip(".,:-") for t in title_tokens if len(t) >= 2}
    title_bonus = 0.10 if user_tokens & title_tokens else 0.0

    return min(1.0, base_score + category_bonus + title_bonus)


def build_explanation(user_tokens: set[str], course: dict, score: float) -> str:
    matched = sorted(matched_tags(user_tokens, course))

    category_match = bool(
        user_tokens & set(re.split(r"\s+", course["category"].lower()))
    )

    if matched and category_match:
        tags_str = ", ".join(matched)
        return (
            f"Matches your interests in {tags_str} and falls directly "
            f"in the {course['category']} category you are interested in."
        )
    elif matched:
        tags_str = ", ".join(matched)
        return f"Directly covers your stated interests: {tags_str}."
    elif category_match:
        return (
            f"Belongs to the {course['category']} category, which aligns "
            f"with your overall interest profile."
        )
    elif score > 0:
        return (
            "Shares conceptual overlap with your interest area, "
            "offering useful complementary knowledge."
        )
    else:
        return "Broadens your learning profile into a related domain."


def rank_courses(
    user_tokens: set[str],
    top_n: int = 5,
) -> list[dict]:
    scored: list[tuple[float, dict]] = []

    for course in CATALOGUE:
        score = compute_similarity(user_tokens, course)
        if score > 0.0:
            enriched = dict(course)
            enriched["score"] = score
            enriched["percentage"] = f"{score * 100:.1f}%"
            enriched["explanation"] = build_explanation(user_tokens, course, score)
            enriched["matched_tags"] = sorted(matched_tags(user_tokens, course))
            scored.append((score, enriched))

    scored.sort(key=lambda pair: pair[0], reverse=True)

    return [item for _, item in scored[:top_n]]


def display_welcome() -> None:
    print()
    print(DIVIDER_THICK)
    print("   AI COURSE RECOMMENDATION ENGINE")
    print("   Personalised Learning Suggestions")
    print(DIVIDER_THICK)
    print()
    print("  Welcome! This system will recommend online courses")
    print("  tailored to your interests using similarity matching.")
    print()
    print("  Catalogue size : 30 courses")
    print("  Algorithm      : Weighted tag-overlap similarity")
    print("  Top results    : 5 personalised recommendations")
    print()
    print(DIVIDER_THIN)


def display_recommendation(rank: int, course: dict) -> None:
    bar_filled = int(course["score"] * 20)
    bar = "#" * bar_filled + "-" * (20 - bar_filled)

    print()
    print(f"  #{rank}  {course['title']}")
    print(f"      Category  : {course['category'].title()}")
    print(f"      Level     : {course['level'].title()}")
    print(f"      Duration  : {course['duration_hours']} hours")
    print(f"      Match     : [{bar}] {course['percentage']}")

    if course["matched_tags"]:
        tags_display = ", ".join(course["matched_tags"])
        print(f"      Keywords  : {tags_display}")

    wrapped_reason = textwrap.fill(
        course["explanation"],
        width=WRAP_WIDTH,
        initial_indent="      Why      : ",
        subsequent_indent="               ",
    )
    print(wrapped_reason)

    wrapped_desc = textwrap.fill(
        course["description"],
        width=WRAP_WIDTH,
        initial_indent="      About    : ",
        subsequent_indent="               ",
    )
    print(wrapped_desc)
    print(f"      {DIVIDER_THIN[:50]}")


def collect_ratings(recommendations: list[dict]) -> dict[int, int]:
    ratings: dict[int, int] = {}

    print()
    print(DIVIDER_THICK)
    print("  RATE THE RECOMMENDATIONS")
    print(DIVIDER_THICK)
    print("  Rate each course from 1 (poor fit) to 5 (perfect fit).")
    print("  Press Enter to skip a course.")
    print()

    for course in recommendations:
        while True:
            raw = input(f"  Rate '{course['title']}' [1-5 or Enter]: ").strip()
            if raw == "":
                break
            if raw.isdigit() and 1 <= int(raw) <= 5:
                ratings[course["id"]] = int(raw)
                print(f"    Saved: {int(raw)} stars")
                break
            else:
                print("    Please enter a number between 1 and 5.")

    return ratings


def display_statistics(
    recommendations: list[dict],
    ratings: dict[int, int],
) -> None:
    print()
    print(DIVIDER_THICK)
    print("  SESSION STATISTICS")
    print(DIVIDER_THICK)
    print()
    print(f"  {'Course':<35} {'Match':>6}  {'Rating':>6}")
    print(f"  {DIVIDER_THIN}")

    scores = [c["score"] for c in recommendations]
    rated_values = list(ratings.values())

    for course in recommendations:
        rating_display = (
            f"{ratings[course['id']]} / 5"
            if course["id"] in ratings
            else "  -  "
        )
        title_short = course["title"][:33] + ".." if len(course["title"]) > 35 else course["title"]
        print(f"  {title_short:<35} {course['percentage']:>6}  {rating_display:>6}")

    print()
    print(f"  Average similarity score : {sum(scores) / len(scores) * 100:.1f}%")
    print(f"  Highest match            : {max(scores) * 100:.1f}%")
    print(f"  Lowest match             : {min(scores) * 100:.1f}%")

    if rated_values:
        avg_rating = sum(rated_values) / len(rated_values)
        print(f"  Courses rated            : {len(rated_values)}")
        print(f"  Average user rating      : {avg_rating:.1f} / 5")

        best_rated_id = max(ratings, key=lambda cid: ratings[cid])
        best_rated = next(c for c in recommendations if c["id"] == best_rated_id)
        print(f"  Highest rated course     : {best_rated['title']}")
    else:
        print("  No ratings were provided this session.")


def get_user_interests() -> set[str]:
    print()
    print("  Enter your interests or topics you want to learn.")
    print("  You can enter multiple interests separated by commas.")
    print()
    print("  Examples:")
    print("    python, data, machine learning")
    print("    web development, api, backend")
    print("    deep learning, neural networks")
    print()

    while True:
        raw = input("  Your interests: ").strip()

        if not raw:
            print("  Input cannot be empty. Please enter at least one interest.")
            continue

        tokens = normalise_input(raw)

        if not tokens:
            print("  No valid keywords detected. Please use letters only.")
            continue

        print()
        print(f"  Recognised interests: {', '.join(sorted(tokens))}")
        return tokens


def run() -> None:
    os.system("cls" if os.name == "nt" else "clear")
    display_welcome()

    continue_session = True

    while continue_session:
        user_tokens = get_user_interests()

        recommendations = rank_courses(user_tokens, top_n=5)

        print()
        print(DIVIDER_THICK)
        print("  TOP 5 RECOMMENDED COURSES FOR YOU")
        print(DIVIDER_THICK)

        if not recommendations:
            print()
            print("  No matching courses found for your interests.")
            print("  Try broader keywords such as 'data', 'web', or 'python'.")
        else:
            for rank, course in enumerate(recommendations, start=1):
                display_recommendation(rank, course)

            ratings = collect_ratings(recommendations)
            display_statistics(recommendations, ratings)

        print()
        again = input("  Search again with different interests? [y/n]: ").strip().lower()
        continue_session = again in ("y", "yes")

    print()
    print(DIVIDER_THICK)
    print("  Thank you for using the AI Recommendation Engine.")
    print("  Keep learning — consistency beats intensity.")
    print(DIVIDER_THICK)
    print()


if __name__ == "__main__":
    run()