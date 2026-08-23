import sys

print("Python:", sys.version)
if sys.version_info[:2] != (3,14):
    raise SystemExit("This project requires Python 3.14.x")

import fastapi, streamlit, pandas, numpy, sklearn, pydantic, openpyxl, pypdf
print("fastapi:", fastapi.__version__)
print("streamlit:", streamlit.__version__)
print("pandas:", pandas.__version__)
print("numpy:", numpy.__version__)
print("scikit-learn:", sklearn.__version__)
print("pydantic:", pydantic.__version__)
print("openpyxl:", openpyxl.__version__)
print("pypdf:", pypdf.__version__)
print("Runtime check: OK")
