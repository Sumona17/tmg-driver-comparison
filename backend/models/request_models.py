from pydantic import BaseModel
from typing import Any, Dict, List

class CompareRequest(BaseModel):
    renewal_drivers: List[Dict[str, Any]]
