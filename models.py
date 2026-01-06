from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime

@dataclass
class CodeAnalysis:
    id: Optional[int]
    code_content: str
    language: str
    error_description: Optional[str]
    optimization_suggestions: Optional[str]
    difficulty_level: str
    algorithm_tags: List[str]
    created_at: datetime

@dataclass
class AlgorithmTag:
    id: int
    tag_name: str
    description: str