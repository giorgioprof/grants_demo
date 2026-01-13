import os
import sys
from unittest.mock import MagicMock

# Set these here to avoid EnvSettings breaking
# when imported in tests further below
os.environ["DATABASE_USER"] = ""
os.environ["DATABASE_PASSWORD"] = ""
os.environ["DATABASE_DB"] = ""
os.environ["DATABASE_HOST"] = ""
