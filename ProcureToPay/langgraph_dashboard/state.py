# from pydantic import BaseModel
# from typing import Any, Dict, List, Optional


# class P2PState(BaseModel):
#     request_id: Optional[str] = None
#     raw_data: Optional[Dict[str, Any]] = None
#     cleaned_data: Optional[Dict[str, Any]] = None
#     anomalies: Optional[List[Dict[str, Any]]] = []
#     anomalies_summary: str
#     root_causes: Optional[List[Dict[str, Any]]] = []
#     forecasts: Optional[List[Dict[str, Any]]] = []
#     recommendations: Optional[List[Dict[str, Any]]] = []
#     user_satisfied: bool = False
#     logs: List[str] = []

#     def add_log(self, msg: str):
#         self.logs.append(msg)