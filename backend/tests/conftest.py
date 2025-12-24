"""Pytest configuration and shared fixtures for textbook agent tests."""

import json
import pytest
from unittest.mock import Mock, AsyncMock, MagicMock
from datetime import datetime


# ===========================
# Sample Test Data
# ===========================

SAMPLE_OUTLINE = {
    "title": "Robot Kinematics",
    "sections": [
        {
            "title": "Introduction to Kinematics",
            "learning_objectives": [
                "Understand the basics of robot kinematics",
                "Learn coordinate frames and transformations"
            ]
        },
        {
            "title": "Denavit-Hartenberg Parameters",
            "learning_objectives": [
                "Apply DH parameter convention",
                "Model robot links and joints"
            ]
        },
        {
            "title": "Forward Kinematics",
            "learning_objectives": [
                "Calculate end-effector position",
                "Compute transformation matrices"
            ]
        }
    ]
}

SAMPLE_RAG_DOCUMENTS = [
    {
        "id": "craig_intro_robotics_1",
        "title": "Introduction to Robotics - Kinematics",
        "content": "The Denavit-Hartenberg convention defines four parameters (a, d, theta, alpha) for each link. These parameters uniquely define the transformation from one joint to the next.",
        "source": "Craig, J.J. (2005). Introduction to Robotics: Mechanics and Control",
        "page": "65-72",
        "confidence": 0.95
    },
    {
        "id": "craig_intro_robotics_2",
        "title": "Forward Kinematics",
        "content": "Forward kinematics solves for the end-effector position and orientation given joint angles. The solution involves computing the product of transformation matrices.",
        "source": "Craig, J.J. (2005). Introduction to Robotics: Mechanics and Control",
        "page": "95-108",
        "confidence": 0.93
    },
    {
        "id": "siciliano_robotics_modelling",
        "title": "Robotics: Modelling, Planning and Control",
        "content": "Transformation matrices in SE(3) represent both rotation and translation. The homogeneous representation enables efficient computation of kinematic chains.",
        "source": "Siciliano, B., et al. (2010). Robotics: Modelling, Planning and Control",
        "page": "45-62",
        "confidence": 0.92
    },
    {
        "id": "denavit_hartenberg_1955",
        "title": "A kinematic notation for lower-pair mechanisms based on matrices",
        "content": "Denavit, J., & Hartenberg, R. S. (1955). A kinematic notation for lower-pair mechanisms based on matrices. Journal of Applied Mechanics, 22, 215-221.",
        "source": "Denavit & Hartenberg (1955)",
        "page": "215-221",
        "confidence": 0.98
    }
]

SAMPLE_GLOSSARY = {
    "glossary_metadata": {
        "version": "1.0",
        "language": "en",
        "domain": "robotics",
        "last_updated": datetime.now().isoformat()
    },
    "entries": [
        {
            "id": "kin_001",
            "term": "Denavit-Hartenberg Parameter",
            "aliases": ["DH Parameter", "DH Convention", "DH notation"],
            "definition": "A systematic method for assigning coordinate frames to robotic joints using four parameters (a, d, θ, α) to describe link transformations.",
            "category": "Kinematics",
            "confidence": 0.95,
            "sources": [
                {
                    "document_id": "craig_intro_robotics_1",
                    "page": "65-72",
                    "section": "Kinematics of Manipulators"
                }
            ],
            "related_terms": ["Forward Kinematics", "Inverse Kinematics", "Transformation Matrix"],
            "chapters": ["Robot_Kinematics", "Link_Analysis"],
            "latex_notation": "\\theta_i, d_i, a_i, \\alpha_i"
        },
        {
            "id": "kin_002",
            "term": "Forward Kinematics",
            "aliases": ["FK", "forward problem"],
            "definition": "The problem of finding the end-effector position and orientation given joint angles and robot structure.",
            "category": "Kinematics",
            "confidence": 0.93,
            "sources": [
                {
                    "document_id": "craig_intro_robotics_2",
                    "page": "95-108",
                    "section": "Forward Kinematics"
                }
            ],
            "related_terms": ["Inverse Kinematics", "Transformation Matrix", "End-Effector"],
            "chapters": ["Robot_Kinematics", "Advanced_Kinematics"],
            "latex_notation": "T_{ee} = T_1 T_2 \\cdots T_n"
        },
        {
            "id": "kin_003",
            "term": "Transformation Matrix",
            "aliases": ["Homogeneous transformation", "T matrix"],
            "definition": "A 4x4 matrix in SE(3) that represents both rotation and translation in 3D space.",
            "category": "Mathematics",
            "confidence": 0.94,
            "sources": [
                {
                    "document_id": "siciliano_robotics_modelling",
                    "page": "45-62",
                    "section": "Kinematics"
                }
            ],
            "related_terms": ["Rotation Matrix", "Homogeneous Coordinates", "Pose"],
            "chapters": ["Robot_Kinematics", "Mathematics_Background"],
            "latex_notation": "T = \\begin{bmatrix} R & p \\\\ 0 & 1 \\end{bmatrix}"
        }
    ]
}


# ===========================
# Pytest Fixtures
# ===========================

@pytest.fixture
def sample_outline():
    """Provide sample chapter outline for testing."""
    return SAMPLE_OUTLINE.copy()


@pytest.fixture
def sample_rag_documents():
    """Provide sample RAG documents for testing."""
    return [doc.copy() for doc in SAMPLE_RAG_DOCUMENTS]


@pytest.fixture
def sample_glossary():
    """Provide sample glossary for testing."""
    return SAMPLE_GLOSSARY.copy()


@pytest.fixture
def mock_rag_client(sample_rag_documents):
    """Mock RAG client for testing."""
    client = AsyncMock()

    async def mock_search(query: str, top_k: int = 5):
        """Mock semantic search returning sample documents."""
        return sample_rag_documents[:top_k]

    async def mock_retrieve_citations(query: str, top_k: int = 3):
        """Mock citation retrieval."""
        docs = sample_rag_documents[:top_k]
        return [
            {
                "source_id": doc["id"],
                "document_id": doc["id"],
                "title": doc["title"],
                "content": doc["content"],
                "source": doc["source"],
                "page": doc.get("page", ""),
                "confidence": doc.get("confidence", 0.85)
            }
            for doc in docs
        ]

    async def mock_health():
        """Mock health check."""
        return {"status": "ok", "service": "qdrant"}

    client.search = mock_search
    client.retrieve_citations = mock_retrieve_citations
    client.health = mock_health
    return client


@pytest.fixture
def mock_glossary_service(sample_glossary):
    """Mock glossary service for testing."""
    service = Mock()

    def mock_lookup(term: str):
        """Mock glossary lookup."""
        for entry in sample_glossary["entries"]:
            if term.lower() == entry["term"].lower():
                return entry
            if term.lower() in [alias.lower() for alias in entry.get("aliases", [])]:
                return entry
        return None

    def mock_validate(chapter_content: str):
        """Mock glossary validation."""
        issues = []
        for entry in sample_glossary["entries"]:
            if entry["term"] not in chapter_content:
                issues.append({
                    "term": entry["term"],
                    "issue": "MISSING_TERM",
                    "message": f"Term '{entry['term']}' not found in chapter"
                })
        return issues

    def mock_get_urdu_mapping(term: str):
        """Mock Urdu translation mapping."""
        entry = mock_lookup(term)
        if entry:
            return {
                "en": entry["term"],
                "ur": f"{entry['term']} (ترجمہ)",
                "confidence": 0.9
            }
        return None

    service.lookup = mock_lookup
    service.validate = mock_validate
    service.get_urdu_mapping = mock_get_urdu_mapping
    service.glossary = sample_glossary
    return service


@pytest.fixture
def mock_llm_client():
    """Mock LLM client for deterministic testing."""
    client = AsyncMock()

    async def mock_generate_prose(prompt: str, temperature: float = 0):
        """Mock prose generation."""
        return """Robot kinematics is the study of motion without considering forces [1].
        The Denavit-Hartenberg convention provides a systematic approach to assign coordinate frames [2].
        Forward kinematics solves for the end-effector position given joint angles [3]."""

    async def mock_generate_code(prompt: str, language: str = "python"):
        """Mock code generation."""
        if language == "python":
            return '''def forward_kinematics(dh_params, joint_angles):
    """
    Calculate forward kinematics using DH parameters.

    Args:
        dh_params: List of DH parameters (a, d, theta, alpha)
        joint_angles: List of joint angles in radians

    Returns:
        Transformation matrix T (4x4)
    """
    T = np.eye(4)
    for i, (a, d, theta, alpha) in enumerate(dh_params):
        theta_i = theta + joint_angles[i]
        T_i = compute_transformation_matrix(a, d, theta_i, alpha)
        T = T @ T_i
    return T'''
        return "// Code generation not implemented for this language"

    async def mock_generate_with_temperature(prompt: str, temperature: float = 0):
        """Mock temperature-controlled generation."""
        return f"Generated content (temperature={temperature})"

    client.generate_prose = mock_generate_prose
    client.generate_code = mock_generate_code
    client.generate = mock_generate_with_temperature
    return client


@pytest.fixture
def mock_database():
    """Mock database for testing."""
    db = Mock()
    db.session = Mock()
    db.session.add = Mock()
    db.session.commit = Mock()
    db.session.query = Mock()
    return db


@pytest.fixture
def mock_redis():
    """Mock Redis client for testing."""
    redis = AsyncMock()

    async def mock_get(key: str):
        return None

    async def mock_set(key: str, value: str, ex: int = None):
        return True

    async def mock_delete(key: str):
        return True

    redis.get = mock_get
    redis.set = mock_set
    redis.delete = mock_delete
    return redis


@pytest.fixture
def mock_qdrant():
    """Mock Qdrant vector database for testing."""
    qdrant = Mock()
    qdrant.recreate_collection = Mock()
    qdrant.upsert = Mock()
    qdrant.search = Mock(return_value=[
        {
            "id": "doc_1",
            "score": 0.95,
            "payload": {"document_id": "craig_intro_robotics_1", "content": "Sample content"}
        }
    ])
    qdrant.collection_info = Mock(return_value={"status": "ok", "points_count": 1000})
    return qdrant


# ===========================
# Pytest Configuration
# ===========================

@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    import asyncio
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(autouse=True)
def reset_mocks(mock_rag_client, mock_glossary_service, mock_llm_client):
    """Reset all mocks before each test."""
    mock_rag_client.reset_mock()
    mock_glossary_service.reset_mock()
    mock_llm_client.reset_mock()
    yield
