import time
from collections import defaultdict, deque
from fastapi import HTTPException, Request

_hits = defaultdict(deque)

def rate_limit(request: Request, limit: int = 30, window: int = 60):
    key = request.client.host if request.client else "unknown"
    now = time.time()
    q = _hits[key]
    while q and q[0] <= now - window:
        q.popleft()
    if len(q) >= limit:
        raise HTTPException(429, "Muitas requisições. Tente novamente em instantes.")
    q.append(now)
