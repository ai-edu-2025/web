"""Seed the database with sample questions.

Usage:
    cd backend
    uv run python seed.py

Creates 2 questions per topic (1 quiz + 1 coding) for all 7 topics.
Safe to run multiple times — clears existing data first.
"""

from __future__ import annotations

import asyncio

from sqlalchemy import delete

from database import AsyncSessionLocal
from models import Question

QUESTIONS = [
    # ── algorithms ──────────────────────────────────────────────────────────
    {
        "topic": "algorithms",
        "subtopic": "binary search",
        "difficulty": "medium",
        "type": "single_choice",
        "prompt": "What is the time complexity of binary search on a sorted array of *n* elements?",
        "choices": [
            {"id": "a", "text": "O(n)"},
            {"id": "b", "text": "O(log n)"},
            {"id": "c", "text": "O(n log n)"},
            {"id": "d", "text": "O(1)"},
        ],
        "correct_answers": ["b"],
        "explanation": "Binary search halves the search space on each step, giving O(log n) time.",
    },
    {
        "topic": "algorithms",
        "subtopic": "two pointers",
        "difficulty": "easy",
        "type": "coding",
        "prompt": (
            "Given a sorted array of integers and a target sum, return the 1-based indices "
            "of the two numbers that add up to the target. Exactly one solution exists.\n\n"
            "**Input**: Two lines — first line is space-separated integers, second is the target.\n"
            "**Output**: Two space-separated 1-based indices.\n\n"
            "Example:\n```\n2 7 11 15\n9\n```\nOutput: `1 2`"
        ),
        "starter_code": "nums = list(map(int, input().split()))\ntarget = int(input())\n# your code here\n",
        "test_cases": [
            {"input": "2 7 11 15\n9", "expected_output": "1 2", "hidden": False},
            {"input": "2 3 4\n6", "expected_output": "1 3", "hidden": False},
            {"input": "1 2 3 4 5\n9", "expected_output": "4 5", "hidden": True},
        ],
    },
    # ── data-structures ──────────────────────────────────────────────────────
    {
        "topic": "data-structures",
        "subtopic": "hash map",
        "difficulty": "easy",
        "type": "single_choice",
        "prompt": "What is the average-case time complexity of a lookup in a hash map?",
        "choices": [
            {"id": "a", "text": "O(1)"},
            {"id": "b", "text": "O(log n)"},
            {"id": "c", "text": "O(n)"},
            {"id": "d", "text": "O(n²)"},
        ],
        "correct_answers": ["a"],
        "explanation": "Hash maps use a hash function to compute an index, giving O(1) average lookup.",
    },
    {
        "topic": "data-structures",
        "subtopic": "stack",
        "difficulty": "easy",
        "type": "coding",
        "prompt": (
            "Check if a string of brackets is valid. "
            "A string is valid if every opening bracket has a matching closing bracket in the correct order.\n\n"
            "**Input**: A single string of characters `()[]{}` only.\n"
            "**Output**: `true` or `false`.\n\n"
            "Example: `()[]{}` → `true`, `([)]` → `false`"
        ),
        "starter_code": "s = input()\n# your code here\n",
        "test_cases": [
            {"input": "()[]{}", "expected_output": "true", "hidden": False},
            {"input": "([)]", "expected_output": "false", "hidden": False},
            {"input": "{[]}", "expected_output": "true", "hidden": True},
            {"input": "", "expected_output": "true", "hidden": True},
        ],
    },
    # ── ml ───────────────────────────────────────────────────────────────────
    {
        "topic": "ml",
        "subtopic": "gradient descent",
        "difficulty": "medium",
        "type": "single_choice",
        "prompt": "In gradient descent, the learning rate controls what?",
        "choices": [
            {"id": "a", "text": "The number of training epochs"},
            {"id": "b", "text": "The size of the step taken in the direction of the negative gradient"},
            {"id": "c", "text": "The number of hidden layers in the model"},
            {"id": "d", "text": "The batch size used during training"},
        ],
        "correct_answers": ["b"],
        "explanation": (
            "The learning rate α scales the gradient update: θ = θ − α∇L. "
            "A large α can overshoot; a small α converges slowly."
        ),
    },
    {
        "topic": "ml",
        "subtopic": "linear regression",
        "difficulty": "easy",
        "type": "coding",
        "prompt": (
            "Compute the mean squared error (MSE) between predictions and targets.\n\n"
            "**Input**: Two lines of space-separated floats — predictions, then targets.\n"
            "**Output**: The MSE rounded to 4 decimal places.\n\n"
            "Example:\n```\n1.0 2.0 3.0\n1.5 2.5 2.5\n```\nOutput: `0.1667`"
        ),
        "starter_code": "preds = list(map(float, input().split()))\ntargets = list(map(float, input().split()))\n# your code here\n",
        "test_cases": [
            {"input": "1.0 2.0 3.0\n1.5 2.5 2.5", "expected_output": "0.1667", "hidden": False},
            {"input": "0.0 0.0\n1.0 1.0", "expected_output": "1.0000", "hidden": False},
            {"input": "3.0 3.0 3.0\n3.0 3.0 3.0", "expected_output": "0.0000", "hidden": True},
        ],
    },
    # ── deep-learning ────────────────────────────────────────────────────────
    {
        "topic": "deep-learning",
        "subtopic": "activation functions",
        "difficulty": "medium",
        "type": "multi_choice",
        "prompt": "Which of the following activation functions can suffer from the **vanishing gradient** problem?",
        "choices": [
            {"id": "a", "text": "Sigmoid"},
            {"id": "b", "text": "Tanh"},
            {"id": "c", "text": "ReLU"},
            {"id": "d", "text": "Softmax (in output layer)"},
        ],
        "correct_answers": ["a", "b"],
        "explanation": (
            "Sigmoid and Tanh both saturate at extreme values, squashing gradients toward zero. "
            "ReLU avoids this in its positive range. Softmax gradients depend on the loss."
        ),
    },
    {
        "topic": "deep-learning",
        "subtopic": "backpropagation",
        "difficulty": "medium",
        "type": "coding",
        "prompt": (
            "Implement the **sigmoid** function: σ(x) = 1 / (1 + e^(-x)).\n\n"
            "**Input**: A single float.\n"
            "**Output**: The sigmoid value rounded to 6 decimal places.\n\n"
            "Example: `0.0` → `0.500000`"
        ),
        "starter_code": "import math\nx = float(input())\n# your code here\n",
        "test_cases": [
            {"input": "0.0", "expected_output": "0.500000", "hidden": False},
            {"input": "1.0", "expected_output": "0.731059", "hidden": False},
            {"input": "-1.0", "expected_output": "0.268941", "hidden": True},
            {"input": "100.0", "expected_output": "1.000000", "hidden": True},
        ],
    },
    # ── cuda ─────────────────────────────────────────────────────────────────
    {
        "topic": "cuda",
        "subtopic": "thread hierarchy",
        "difficulty": "medium",
        "type": "single_choice",
        "prompt": "In CUDA, what is the maximum number of threads per block on most modern GPUs?",
        "choices": [
            {"id": "a", "text": "256"},
            {"id": "b", "text": "512"},
            {"id": "c", "text": "1024"},
            {"id": "d", "text": "2048"},
        ],
        "correct_answers": ["c"],
        "explanation": (
            "Since CUDA compute capability 2.0, the maximum threads per block is 1024. "
            "Common configurations are 128, 256, or 512 threads per block."
        ),
    },
    {
        "topic": "cuda",
        "subtopic": "memory",
        "difficulty": "hard",
        "type": "single_choice",
        "prompt": "Which CUDA memory type is shared among all threads in a **block** and has very low latency?",
        "choices": [
            {"id": "a", "text": "Global memory"},
            {"id": "b", "text": "Shared memory"},
            {"id": "c", "text": "Constant memory"},
            {"id": "d", "text": "Texture memory"},
        ],
        "correct_answers": ["b"],
        "explanation": (
            "Shared memory (declared with `__shared__`) resides on-chip, is scoped to the thread block, "
            "and has latency comparable to registers — ~100× faster than global memory."
        ),
    },
    # ── system-design ────────────────────────────────────────────────────────
    {
        "topic": "system-design",
        "subtopic": "CAP theorem",
        "difficulty": "medium",
        "type": "multi_choice",
        "prompt": "According to the **CAP theorem**, a distributed system can guarantee at most two of the three properties simultaneously. Which two does a traditional SQL database (without partitioning) typically prioritize?",
        "choices": [
            {"id": "a", "text": "Consistency"},
            {"id": "b", "text": "Availability"},
            {"id": "c", "text": "Partition tolerance"},
        ],
        "correct_answers": ["a", "b"],
        "explanation": (
            "Traditional RDBMS prioritize Consistency and Availability (CA). "
            "They sacrifice Partition Tolerance — in a network partition, they halt rather than serve stale data."
        ),
    },
    {
        "topic": "system-design",
        "subtopic": "load balancing",
        "difficulty": "easy",
        "type": "single_choice",
        "prompt": "Which load balancing algorithm routes each new request to the server with the **fewest active connections**?",
        "choices": [
            {"id": "a", "text": "Round Robin"},
            {"id": "b", "text": "Least Connections"},
            {"id": "c", "text": "IP Hash"},
            {"id": "d", "text": "Random"},
        ],
        "correct_answers": ["b"],
        "explanation": (
            "Least Connections tracks active connections per server and routes to the one with the minimum, "
            "making it well-suited for requests with variable processing times."
        ),
    },
    # ── mlops ────────────────────────────────────────────────────────────────
    {
        "topic": "mlops",
        "subtopic": "model versioning",
        "difficulty": "easy",
        "type": "single_choice",
        "prompt": "Which MLOps practice ensures that a model's training data, code, and hyperparameters are recorded so experiments can be reproduced?",
        "choices": [
            {"id": "a", "text": "Feature scaling"},
            {"id": "b", "text": "Experiment tracking"},
            {"id": "c", "text": "Data augmentation"},
            {"id": "d", "text": "Model quantization"},
        ],
        "correct_answers": ["b"],
        "explanation": (
            "Experiment tracking (e.g., MLflow, W&B) logs metrics, parameters, artifacts, and code versions, "
            "enabling full reproducibility of any prior experiment."
        ),
    },
    {
        "topic": "mlops",
        "subtopic": "CI/CD for ML",
        "difficulty": "medium",
        "type": "single_choice",
        "prompt": "In a CI/CD pipeline for machine learning, what is **model validation** typically gated on before deployment?",
        "choices": [
            {"id": "a", "text": "The model file size being below a threshold"},
            {"id": "b", "text": "Performance metrics on a held-out evaluation set exceeding a baseline"},
            {"id": "c", "text": "The training loss reaching zero"},
            {"id": "d", "text": "The number of parameters being reduced"},
        ],
        "correct_answers": ["b"],
        "explanation": (
            "Model validation gates deployment on evaluation metrics (e.g., accuracy, F1, AUC) "
            "surpassing a baseline or the current production model. Training loss alone is insufficient."
        ),
    },
]


async def seed():
    async with AsyncSessionLocal() as session:
        # Clear existing questions (cascades to submissions)
        await session.execute(delete(Question))
        await session.commit()

        for q in QUESTIONS:
            session.add(Question(**q))
        await session.commit()

    print(f"✅ Seeded {len(QUESTIONS)} questions across all 7 topics.")


if __name__ == "__main__":
    asyncio.run(seed())
