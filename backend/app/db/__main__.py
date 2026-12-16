import sys

from backend.app.db.seed import seed
from backend.app.db.store import migrate

migrate()
if sys.argv[1] == "seed":
    seed()
print("B", sys.argv[1], "OK")
