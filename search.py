import lancedb
from sentence_transformers import SentenceTransformer

# --------------------------------------------------------------
# CONFIG
# --------------------------------------------------------------

DB_PATH = "data/lancedb"
TABLE_NAME = "docling"

# Must match the model used in ingest.py
model = SentenceTransformer("all-MiniLM-L6-v2")

# --------------------------------------------------------------
# CONNECT TO LANCEDB
# --------------------------------------------------------------

db = lancedb.connect(DB_PATH)
table = db.open_table(TABLE_NAME)

# --------------------------------------------------------------
# QUERY INPUT
# --------------------------------------------------------------

query = "what's docling?"

# Convert query → vector (IMPORTANT STEP)
query_vector = model.encode(query).tolist()

# --------------------------------------------------------------
# VECTOR SEARCH
# --------------------------------------------------------------

results = (
    table.search(query_vector)
    .limit(3)
    .to_pandas()
)

# --------------------------------------------------------------
# OUTPUT RESULTS
# --------------------------------------------------------------

print("\n🔎 Top Results:\n")

for i, row in results.iterrows():
    print(f"Result {i+1}")
    print("Text:", row["text"][:300])  # preview only
    print("Metadata:", row["metadata"])
    print("-" * 80)