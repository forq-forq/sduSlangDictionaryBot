from dataclasses import dataclass

@dataclass
class SlangWord:
    id: int
    term: str
    category: str
    definition: str
    origin: str
